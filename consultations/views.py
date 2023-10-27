from datetime import datetime, timedelta

from datetimerange import DateTimeRange
from django.db.models import Prefetch
from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.generics import ListAPIView

from consultations.models import Consultation
from consultations.serializers import ConsultationSerializer, SpecialistsAvailableTimeSerializer
from staff.models import Specialist


def index_view(request):
    if request.method == 'GET':
        return render(request, 'consultations/test.html')


class ConsultationViewSet(viewsets.ModelViewSet):
    serializer_class = ConsultationSerializer
    http_method_names = ["post", "get"]

    def get_queryset(self):
        return Consultation.objects.all()


class SpecialistsAvailableTimeView(ListAPIView):
    serializer_class = SpecialistsAvailableTimeSerializer
    START_TIME = 12
    END_TIME = 17

    def get_date_with_offset(self, date, hours):
        datetime_obj = datetime.strptime(date.__str__(), "%Y-%m-%d")
        return datetime_obj + timedelta(hours=hours)

    def get_queryset(self):
        queryset = Specialist.objects.prefetch_related(
            Prefetch("consultations", queryset=Consultation.objects.filter(start_time__gt=datetime.now()))
        ).select_related("user").all()

        for specialist in queryset:
            consultations = specialist.consultations.all()
            consultations_ranges = [DateTimeRange(cons.start_time, cons.end_time) for cons in consultations]
            week_range = DateTimeRange(start_datetime=datetime.today() + timedelta(days=1),
                                       end_datetime=datetime.today() + timedelta(days=7))
            for day in week_range.range(timedelta(days=1)):
                if day.weekday() < 5:
                    date = day.date()
                    day_time_range = DateTimeRange(self.get_date_with_offset(date, self.START_TIME),
                                                   self.get_date_with_offset(date, self.END_TIME))
                    print(day_time_range)
            break

        return queryset
