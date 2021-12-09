from rest_framework import serializers

from kindergarten.models import VBMAPP, VbmappFirstLevel, VbmappSecondLevel, VbmappThirdLevel


class VBMAPPSerializer(serializers.ModelSerializer):
    class Meta:
        model = VBMAPP
        fields = '__all__'


class VBMAPPFirstLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = VbmappFirstLevel
        fields = '__all__'


class VBMAPPSecondLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = VbmappSecondLevel
        fields = '__all__'


class VBMAPPThirdLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = VbmappThirdLevel
        fields = '__all__'
