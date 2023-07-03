import http
import json

from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth import login as log_in, logout as log_out
from django.core.exceptions import ObjectDoesNotExist
from django.http import Http404, JsonResponse, HttpResponseRedirect
from django.shortcuts import redirect
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from drf_excel.fields import XLSXListField
from drf_excel.renderers import XLSXRenderer
from drf_excel.utilities import get_attribute, XLSXStyle, set_cell_style
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from openpyxl.drawing.image import Image
from openpyxl.styles import PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.workbook import Workbook
from openpyxl.worksheet.views import SheetView
from openpyxl.writer.excel import save_virtual_workbook
from rest_framework import viewsets, status, mixins
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework.decorators import action
from rest_framework.exceptions import AuthenticationFailed, APIException
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from django.conf import settings
from core.defaults.permissions import IsSpecialist, IsSupervisor, IsSuperuser
from core.serializers import ExceptionSerializer
from kindergarten.models import Lesson
from users.services.unienv import login_with_unienv_user_profile, get_profile, get_token, _get_redirect_uri
from staff.models import Specialist
from staff.serializers import SpecialistSerializer, NotNestedSpecialistSerializer
from users.models import RegistrationCode, AccountConfirm
from users.serializers import TokenSerializer, LoginSerializer, CreateUserSerializer, UserSerializer, \
    ConfirmCodeSerializer, ProfileSerializer, PasswordSerializer, SpecialistTimetableSerializer, \
    SpecialistTimetableExportExcelSerializer
from users.services import update_specialist_experience
from users.tasks import send_smtp


def get_authorization_start_url(request) -> HttpResponseRedirect:
    authorization_url = (
        f"{settings.UNIENV_HOST}/oauth/authorize/?"
        f"response_type=code&"
        f"client_id={settings.UNIENV_CLIENT_ID}&"
        f"redirect_uri={_get_redirect_uri(request)}"
    )

    return HttpResponseRedirect(authorization_url)


@csrf_exempt
def oauth_callback(request) -> HttpResponseRedirect | JsonResponse:
    code = request.GET.get('code')

    if code:
        token = get_token(request, code)
        profile = get_profile(token)
        login_with_unienv_user_profile(request, profile)

        url = reverse('groups-list')
        return HttpResponseRedirect(url)
    else:
        return JsonResponse({'message': 'Authorization code is missing.'})


class AuthViewSet(viewsets.GenericViewSet):
    """
    ViewSet with user model
    """
    queryset = get_user_model().objects
    serializer_class = UserSerializer

    permission_classes = (AllowAny,)

    @swagger_auto_schema(
        operation_description='User signup',
        responses={
            200: openapi.Response('Successful signup response', CreateUserSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),
        }
    )
    @action(
        methods=['post'],
        detail=False,
        url_path='signup',
        url_name='signup',
        serializer_class=CreateUserSerializer,
    )
    def signup(self, request: Request, *args, **kwargs) -> Response:
        serializer = CreateUserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if serializer.validated_data.get('code') is not None:
            serializer.validated_data['role'] = "specialist"
            code = serializer.validated_data.pop('code')
            user = serializer.save()
            registration_code = RegistrationCode.objects.get(code=code)
            registration_code.used = True
            registration_code.save()
        else:
            serializer.validated_data['role'] = "parent"
            user = serializer.save()

        account_confirm = AccountConfirm.objects.create(user=user)
        account_confirm.refresh_from_db()
        send_smtp.delay(serializer.data['email'], account_confirm.confirm_code)

        serializer = self.get_serializer(user)
        return Response(serializer.data, status=http.HTTPStatus.CREATED)

    @swagger_auto_schema(
        operation_description='User Authentication. Add received token to header [Authorization: Token TOKEN]',
        responses={
            200: openapi.Response('Successful authentication response', TokenSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),
            401: openapi.Response('Invalid credentials response', ExceptionSerializer),
        }
    )
    @action(
        methods=['post'],
        detail=False,
        url_path='login',
        url_name='login',
        serializer_class=LoginSerializer,
    )
    def login(self, request: Request, *args, **kwargs) -> Response:
        """
        Authentication. Add received token to header:
            Authorization: Token <TOKEN>

        :param request: Http Request sent by user
        :type request: Request
        :raises AuthenticationFailed: Incorrect credentials:
        :return: returns Http Response with token and user info
        :rtype: Response
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(email=serializer.data['email'], password=serializer.data['password'])

        if not user:
            raise AuthenticationFailed()

        if next := request.GET.get('next'):
            return redirect(next)

        if not user.is_active:
            raise AuthenticationFailed(
                detail="На вашу почту отправлено письмо. Необходимо подтвердить почту, перейдя по ссылке в письме.")

        if user.last_login is None:
            log_in(request, user)
            log_out(request)

        user_token, created = Token.objects.get_or_create(user=user)

        serializer = TokenSerializer(data={
            'token': user_token.key,
            'user_id': user_token.user.pk,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'role': user.role
        })
        serializer.is_valid(raise_exception=True)
        return Response(serializer.data)

    @swagger_auto_schema(
        operation_description='User token deleting to logout',
        responses={
            200: openapi.Response('Successful logout response', UserSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),

        }
    )
    @action(
        methods=['post'],
        detail=False,
        url_path='logout',
        url_name='logout',
        authentication_classes=(TokenAuthentication,),
        permission_classes=(IsAuthenticated,),
    )
    def logout(self, request: Request, *args, **kwargs) -> Response:
        """
        Token deleting to logout user

        :param request: Http Request sent by user
        :type request: Request
        :return: returns Http Response with user info
        :rtype: Response
        """
        Token.objects.get(user=request.user).delete()
        return Response(UserSerializer(instance=request.user).data)

    @swagger_auto_schema(
        operation_description='User mail confirmation',
        responses={
            200: openapi.Response('Successful logout response', None),  # empty body returned
            400: openapi.Response('Bad request response', ExceptionSerializer),

        }
    )
    @action(
        methods=['post'],
        detail=False,
        url_path='confirm',
        url_name='confirm',
        authentication_classes=(),
        permission_classes=(),
        serializer_class=ConfirmCodeSerializer
    )
    def confirm(self, request: Request, *args, **kwargs) -> Response:
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ac = AccountConfirm.objects.filter(confirm_code=serializer.validated_data['confirm_code'],
                                           expires__gt=timezone.now())[0]
        user = ac.user
        user.is_email_confirmed = True
        user.save()
        return Response(status=http.HTTPStatus.OK)


class ProfileAPIView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    @swagger_auto_schema(
        operation_description='Get current user',
        responses={
            200: openapi.Response('Successful response', ProfileSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),

        }
    )
    def get(self, request: Request, format=None):
        profile = ProfileSerializer({
            "id": request.user.id,
            "first_name": request.user.first_name,
            "last_name": request.user.last_name,
            "patronymic": "" if request.user.patronymic in [None, ""] else request.user.patronymic,
            "role": request.user.role,
            "email": request.user.email,
            "child_set": [] if request.user.role != "parent" else list(request.user.child_set.all()),
        })

        return Response(data=profile.data)

    @swagger_auto_schema(
        operation_description='Password change',
        request_body=PasswordSerializer,
        responses={
            200: openapi.Response('Successful response', None),
            400: openapi.Response('Bad request response', ExceptionSerializer),

        }
    )
    def put(self, request: Request, format=None):
        password_serializer = PasswordSerializer(data=request.data)
        password_serializer.is_valid(raise_exception=True)
        Token.objects.filter(user=request.user).delete()  # delete all existing tokens after password change
        if request.user.check_password(password_serializer.validated_data['password']):
            raise APIException(detail="Нельзя изменить пароль на текущий", code=400)
        request.user.set_password(password_serializer.validated_data['password'])
        request.user.save()
        return Response({}, status=status.HTTP_200_OK)


class ProfileSpecialistAPIView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsSpecialist | IsSupervisor | IsSuperuser,)

    @swagger_auto_schema(
        operation_description='Current user specialist info',
        responses={
            200: openapi.Response('Successful response', SpecialistSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),

        }
    )
    def get(self, request: Request, format=None):
        try:
            specialist = Specialist.objects.get(user=request.user)
            specialist = update_specialist_experience(specialist)
            serializer = SpecialistSerializer(specialist)
            return Response(data=serializer.data)
        except ObjectDoesNotExist:
            raise Http404()

    @swagger_auto_schema(
        operation_description='Create specialist info for current user',
        request_body=SpecialistSerializer,
        responses={
            200: openapi.Response('Successful response', SpecialistSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),
        }
    )
    def post(self, request: Request, format=None):
        serializer = SpecialistSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(data=serializer.data)

    @swagger_auto_schema(
        operation_description='Create specialist info for current user. Only changed fields need to be saved',
        request_body=NotNestedSpecialistSerializer,
        responses={
            200: openapi.Response('Successful response', SpecialistSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),
        }
    )
    def patch(self, request: Request, format=None):
        instance = Specialist.objects.get(user=request.user)
        serializer = NotNestedSpecialistSerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        instance.refresh_from_db()
        return Response(data=SpecialistSerializer(instance).data)


class SpecialistTimetableAPIView(mixins.ListModelMixin, viewsets.GenericViewSet):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsSpecialist,)

    @swagger_auto_schema(
        operation_description='Current user specialist timetable',
        responses={
            200: openapi.Response('Successful response', SpecialistTimetableSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),

        }
    )
    def list(self, request: Request, *args, **kwargs):
        try:
            specialist = Specialist.objects.get(user=request.user)
            start_date = request.query_params.get('start_date')
            end_date = request.query_params.get('end_date')

            fields = request.query_params.getlist('fields')

            queryset = Lesson.objects.filter(specialist=specialist).prefetch_related('child')\
                .prefetch_related('group').prefetch_related('educational_area')\
                .prefetch_related('organized_educational_activities').order_by('start_date')

            queryset = queryset.filter(start_date__gte=start_date) if start_date else queryset
            queryset = queryset.filter(start_date__lte=end_date) if end_date else queryset
            serializer = SpecialistTimetableSerializer(queryset, many=True)
            return Response(data=serializer.data)
        except ObjectDoesNotExist:
            raise Http404()


class CustomRenderer(XLSXRenderer):
    def render(self, data, accepted_media_type=None, renderer_context=None):
        """
        Render `data` into XLSX workbook, returning a workbook.
        """
        if not self._check_validation_data(data):
            return json.dumps(data)

        if data is None:
            return bytes()

        wb = Workbook()
        self.ws = wb.active

        results = data["results"] if "results" in data else data

        drf_view = renderer_context.get("view")

        # Take header and column_header params from view
        header = get_attribute(drf_view, "header", {})
        use_header = header and header.get("use_header", True)
        self.ws.title = header.get("tab_title", "Report")
        header_title = header.get("header_title", "Report")
        img_addr = header.get("img")
        if img_addr:
            img = Image(img_addr)
            self.ws.add_image(img, "A1")
        header_style = (
            XLSXStyle(header.get("style")) if header and "style" in header else None
        )

        column_header = get_attribute(drf_view, "column_header", {})
        column_header_style = (
            XLSXStyle(column_header.get("style"))
            if column_header and "style" in column_header
            else None
        )
        column_count = 0
        row_count = 1
        if use_header:
            row_count += 1
        # Make column headers
        column_titles = column_header.get("titles", [])

        # If we have results, then flatten field
        # names
        if len(results):

            # Set `xlsx_use_labels = True` inside the API View to enable labels.
            use_labels = getattr(drf_view, "xlsx_use_labels", False)

            # A list of header keys to ignore in our export
            self.ignore_headers = getattr(drf_view, "xlsx_ignore_headers", [])

            # Create a mapping dict named `xlsx_boolean_labels` inside the API View.
            # I.e.: xlsx_boolean_labels: {True: "Yes", False: "No"}
            self.boolean_display = getattr(drf_view, "xlsx_boolean_labels", None)

            # Set dict named column_data_styles with headers as keys and style as value. i.e.
            # column_data_styles = {
            #     'distance': {
            # 	      'fill': {'fill_type': 'solid', 'start_color': 'FFCCFFCC'},
            #         'alignment': {'horizontal': 'center', 'vertical': 'center', 'wrapText': True, 'shrink_to_fit': True},
            # 	      'border_side': {'border_style': 'thin', 'color': 'FF000000'},
            # 	      'font': {'name': 'Arial', 'size': 14, 'bold': True, 'color': 'FF000000'},
            # 	      'format': '0.00E+00'
            # 	  },
            # }
            self.column_data_styles = get_attribute(
                drf_view, "column_data_styles", dict()
            )

            # Set dict of additional columns. Can be useful when wanting to add columns
            # that don't exist in the API response. For example, you could want to
            # show values of a dict in individual cols. Takes key, an optional label
            # and value than can be callable
            # Example:
            # {"Additional Col": { label: "Something (optional)", formatter: my_function }}
            self.custom_cols = getattr(drf_view, "xlsx_custom_cols", dict())

            # Map a specific key to a column (I.e. if the field returns a json) or pass
            # a function to format the value
            # Example with key:
            # {"custom_choice": "display"}, showing 'display' in the
            # 'custom_choice' col
            # Example with function:
            # {"custom_choice": custom_func }, passing the value of 'custom_choice' to
            # 'custom_func', allowing for formatting logic
            self.custom_mappings = getattr(drf_view, "xlsx_custom_mappings", dict())

            self.fields_dict = self._serializer_fields(drf_view.get_serializer())

            xlsx_header_dict = self._flatten_serializer_keys(
                drf_view.get_serializer(), use_labels=use_labels
            )
            if self.custom_cols:
                custom_header_dict = {
                    key: self.custom_cols[key].get("label", None) or key
                    for key in self.custom_cols.keys()
                }
                self.combined_header_dict = dict(
                    list(xlsx_header_dict.items()) + list(custom_header_dict.items())
                )
            else:
                self.combined_header_dict = xlsx_header_dict

            # for column_name, column_label in self.combined_header_dict.items():
            #     if column_name == "row_color":
            #         continue
            #     column_count += 1
            #     if column_count > len(column_titles):
            #         column_name_display = column_label
            #     else:
            #         column_name_display = column_titles[column_count - 1]
            for column_name_display in column_titles:
                column_count += 1
                header_cell = self.ws.cell(
                    row=row_count, column=column_count, value=column_name_display
                )
                set_cell_style(header_cell, column_header_style)
            self.ws.row_dimensions[row_count].height = column_header.get("height", 45)

        # Set the header row
        if use_header:
            last_col_letter = "G"
            if column_count:
                last_col_letter = get_column_letter(column_count)
            self.ws.merge_cells("A1:{}1".format(last_col_letter))

            cell = self.ws.cell(row=1, column=1, value=header_title)
            set_cell_style(cell, header_style)
            self.ws.row_dimensions[1].height = header.get("height", 45)

        # Set column width
        column_width = column_header.get("column_width", 20)
        if isinstance(column_width, list):
            for i, width in enumerate(column_width):
                col_letter = get_column_letter(i + 1)
                self.ws.column_dimensions[col_letter].width = width
        else:
            for ws_column in range(1, column_count + 1):
                col_letter = get_column_letter(ws_column)
                self.ws.column_dimensions[col_letter].width = column_width

        # Make body
        body = get_attribute(drf_view, "body", {})
        self.body_style = (
            XLSXStyle(body.get("style")) if body and "style" in body else None
        )
        if isinstance(results, dict):
            self._make_body(body, results, row_count)
        elif isinstance(results, list):
            for row in results:
                row_count = self._make_body(body, row, row_count)

        # Set sheet view options
        # Example:
        # sheet_view_options = {
        #   'rightToLeft': True,
        #   'showGridLines': False
        # }
        self.sheet_view_options = get_attribute(drf_view, "sheet_view_options", dict())
        self.ws.views.sheetView[0] = SheetView(**self.sheet_view_options)

        return save_virtual_workbook(wb)

    def _make_body(self, body, row, row_count):
        column_count = 0
        row_count += 1
        flattened_row = self._flatten_data(row)
        for header_key in self.combined_header_dict:
            if header_key == "row_color":
                continue
            column_count += 1
            field = flattened_row.get(header_key)
            if isinstance(field, XLSXListField):
                initial_column_count = column_count
                for obj in field.value:
                    column_count = initial_column_count
                    for key, value in obj.items():
                        field = self._drf_to_xlsx_field(key, value)
                        field.cell(self.ws, row_count, column_count)
                        column_count += 1
                    self.ws.row_dimensions[row_count].height = body.get("height", 40)
                    row_count += 1
                row_count -= 1
            else:
                field.cell(self.ws, row_count, column_count) if field else self.ws.cell(
                    row_count, column_count
                )
        self.ws.row_dimensions[row_count].height = body.get("height", 40)
        if "row_color" in row:
            last_letter = get_column_letter(column_count)
            cell_range = self.ws[
                "A{}".format(row_count) : "{}{}".format(last_letter, row_count)
            ]
            fill = PatternFill(fill_type="solid", start_color=row["row_color"])
            for r in cell_range:
                for c in r:
                    c.fill = fill
        return row_count


class SpecialistTimetableExportExcelAPIView(mixins.ListModelMixin, viewsets.GenericViewSet):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsSpecialist,)
    renderer_classes = (CustomRenderer,)
    filename = 'export.xlsx'
    serializer_class = SpecialistTimetableExportExcelSerializer

    column_header = {
        'titles': [
            'Дата',
            'Время',
            'Название',
            'ФИО или группа',
            'Образовательная область',
            'Название организованной образовательной деятельности (ООД)',
            'Тема организованной образовательной деятельности (ООД)',
            'Цель организованной образовательной деятельности (ООД)',
            'Используемая литература (автор, название, № ООД, страница)',
        ],
        'column_width': [15, 22, 30, 30, 38, 38, 33, 32, 37],
        'height': 72,
        'style': {
            'alignment': {
                'horizontal': 'center',
                'vertical': 'center',
                'wrapText': True,
                'shrink_to_fit': True,
            },
            'font': {
                'name': 'Arial',
                'size': 14,
                'bold': True,
                'color': 'FF000000',
            },
        },
    }

    body = {
        'style': {
            'alignment': {
                'horizontal': 'center',
                'vertical': 'center',
                'wrapText': True,
                'shrink_to_fit': True,
            },
            'font': {
                'name': 'Arial',
                'size': 14,
                'bold': False,
                'color': 'FF000000',
            }
        },
        'height': 40,
    }

    @swagger_auto_schema(
        operation_description='Current user specialist timetable',
        responses={
            200: openapi.Response('Successful response', SpecialistTimetableExportExcelSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),

        }
    )
    def list(self, request: Request, *args, **kwargs):
        try:
            specialist = Specialist.objects.get(user=request.user)
            start_date = request.query_params.get('start_date')
            end_date = request.query_params.get('end_date')

            fields = request.query_params.getlist('fields')

            queryset = Lesson.objects.filter(specialist=specialist).prefetch_related('child')\
                .prefetch_related('group').order_by('start_date').all()

            queryset = queryset.filter(start_date__gte=start_date) if start_date else queryset
            queryset = queryset.filter(start_date__lte=end_date) if end_date else queryset

            serializer = SpecialistTimetableExportExcelSerializer(queryset, many=True)
            return Response(data=serializer.data)
        except ObjectDoesNotExist:
            raise Http404()
