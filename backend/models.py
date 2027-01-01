from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String, Text

from .database import Base


class City(Base):
    __tablename__ = "Cities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), unique=True, index=True, nullable=False)
    state = Column(String(120), nullable=True)
    accidents_2023 = Column(Integer, nullable=True)
    accidents_2024 = Column(Integer, nullable=True)
    killed_2024 = Column(Integer, nullable=True)
    injured_2024 = Column(Integer, nullable=True)


class AccidentRecord(Base):
    __tablename__ = "AccidentRecords"

    id = Column(Integer, primary_key=True, index=True)
    source_dataset = Column(String(200), nullable=False)
    accident_date = Column(String(32), nullable=True)
    accident_time = Column(String(16), nullable=True)
    day_of_week = Column(Integer, nullable=True)
    chainage_km = Column(Float, nullable=True)
    severity_code = Column(Integer, nullable=True)
    road_feature = Column(Integer, nullable=True)
    road_condition = Column(Integer, nullable=True)
    weather_code = Column(Integer, nullable=True)


class RoadSegment(Base):
    __tablename__ = "RoadSegments"

    id = Column(Integer, primary_key=True, index=True)
    segment_label = Column(String(64), unique=True, nullable=False)
    chainage_start_km = Column(Float, nullable=False)
    historical_accident_count = Column(Integer, nullable=False)
    relative_risk_score = Column(Float, nullable=False)
    risk_level = Column(String(32), nullable=False)


class WeatherRecord(Base):
    __tablename__ = "WeatherRecords"

    id = Column(Integer, primary_key=True, index=True)
    city = Column(String(120), index=True, nullable=True)
    recorded_at = Column(String(64), nullable=True)
    temperature_c = Column(Float, nullable=True)
    precipitation_mm = Column(Float, nullable=True)
    weather_condition = Column(String(64), nullable=True)


class HotspotCluster(Base):
    __tablename__ = "HotspotClusters"

    id = Column(Integer, primary_key=True, index=True)
    algorithm = Column(String(32), nullable=False)
    cluster_id = Column(Integer, nullable=False)
    chainage_start_km = Column(Float, nullable=False)
    chainage_end_km = Column(Float, nullable=False)
    accident_count = Column(Integer, nullable=False)
    relative_risk_score = Column(Float, nullable=False)
    risk_category = Column(String(32), nullable=False)


class Prediction(Base):
    __tablename__ = "Predictions"

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    model_used = Column(String(64), nullable=False)
    chainage_km = Column(Float, nullable=False)
    hour = Column(Integer, nullable=False)
    day_of_week = Column(Integer, nullable=False)
    predicted_severity_code = Column(Integer, nullable=False)
    predicted_severity_label = Column(String(32), nullable=False)
    segment_relative_risk_score = Column(Float, nullable=False)
    segment_risk_level = Column(String(32), nullable=False)
    shap_explanation_json = Column(Text, nullable=True)


class ModelMetric(Base):
    __tablename__ = "ModelMetrics"

    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(64), unique=True, nullable=False)
    accuracy = Column(Float, nullable=False)
    precision_macro = Column(Float, nullable=False)
    recall_macro = Column(Float, nullable=False)
    macro_f1 = Column(Float, nullable=False)
    recorded_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
