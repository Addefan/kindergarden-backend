from django.urls import include, path
from rest_framework.routers import DefaultRouter

from kindergarten import views

router = DefaultRouter(trailing_slash=True)

router.register("vbmapps", views.VBMappViewSet, basename="vbmapps")
router.register("vbmapps/levels/1", views.VBMappFirstLevelViewSet, basename="vbmapps-levels-1")
router.register("vbmapps/levels/2", views.VBMappSecondLevelViewSet, basename="vbmapps-levels-2")
router.register("vbmapps/levels/3", views.VBMappThirdLevelViewSet, basename="vbmapps-levels-3")
router.register("courses", views.CourseViewSet, basename="courses")
router.register("groups", views.GroupViewSet, basename="groups")
router.register("groupVisits", views.GroupVisitViewSet, basename="group-visits")
router.register("individualVisits", views.IndividualVisitViewSet, basename="individual-visits")
router.register("groupTasks", views.GroupTaskViewSet, basename="group-tasks")
router.register("taskFiles", views.TaskFileViewSet, basename="task-files")
router.register("groupTaskMarks", views.GroupTaskMarkViewSet, basename="group-task-marks")
router.register("courseEvents", views.CourseEventsViewSet, basename="course-events")
router.register("courseTasks", views.CourseTaskViewSet, basename="course-tasks")
router.register("courseTaskMarks", views.CourseTaskMarkViewSet, basename="course-task-marks")
router.register("lesson", views.LessonViewSet, basename="lessons")
router.register("homeWork", views.HomeWorkViewSet, basename="home-works")
router.register("lessonComment", views.LessonCommentViewSet, basename="lesson-comment")
router.register("educationalArea", views.EducationalAreaViewSet, basename="educationalArea")
router.register("menu", views.MenuViewSet, basename="menu")
router.register("menuDishes", views.MenuDishViewSet, basename="dishes")
router.register("attendance", views.GroupAttendanceAggregatedByDateViewSet, basename="attendance")

urlpatterns = [
    path("", include(router.urls)),
    path("dashboard/", views.DashboardView.as_view(), name="group_visit_analytics_in_months"),
    path(
        "courses/<int:course_id>/events/", views.CourseTimetableEventsViewSet.as_view(), name="course_timetable_events"
    ),
    path(
        "lesson/<int:pk>/educational_activities/<int:educational_activity_id>/",
        views.LessonViewSet.as_view({"delete": "delete_educational_activities"}),
        name="delete_educational_activities",
    ),
    path(
        "lesson/<int:pk>/educational_activities/",
        views.LessonViewSet.as_view({"get": "get_educational_activities", "post": "post_educational_activities"}),
        name="organized_educational_activities",
    ),
    path("report/", views.ReportView.as_view(), name="report_by_days"),
    path("report/download/", views.ReportDownloadXLSXView.as_view(), name="download_report"),
    path("vbmapps/sessions", views.AggregatedByChildVBMAPPListAPIView.as_view(), name="vbmapps_sessions"),
    path("vbmapps/details", views.AggregatedByChildVBMAPPDetailAPIView.as_view(), name="vbmapps_details"),
    path("vbmapps/radar_chart", views.VBMAPPRadarChartView.as_view(), name="vbmapps_radar_chart"),
    path("lessons/", views.AllLessonsListAPIView.as_view(), name="lessons"),
    path("image_compress/", views.ImageCompressingView.as_view(), name="image_compress"),
]
