"""Tests for wols.core.create."""

from __future__ import annotations

import warnings
from datetime import UTC, datetime, timedelta, timezone

import pytest

from wols import (
    GrowthStage,
    Specimen,
    SpecimenType,
    Strain,
    WolsValidationError,
    create_specimen,
    validate_specimen,
)
from wols.constants import WOLS_VERSION
from wols.exceptions import WolsWarning


class TestCreateSpecimen:
    """Tests for create_specimen function."""

    def test_minimal_creation(self) -> None:
        """Test creating specimen with minimal required fields."""
        specimen = create_specimen(
            input_type=SpecimenType.CULTURE,
            species="Pleurotus ostreatus",
        )
        assert isinstance(specimen, Specimen)
        assert specimen.id.startswith("wemush:")
        assert specimen.version == "1.5.0"
        assert specimen.type == SpecimenType.CULTURE
        assert specimen.species == "Pleurotus ostreatus"
        assert specimen.created is not None

    def test_full_creation(self) -> None:
        """Test creating specimen with all fields."""
        strain = Strain(name="Blue Oyster", generation="3")
        specimen = create_specimen(
            input_type=SpecimenType.SUBSTRATE,
            species="Pleurotus ostreatus",
            strain=strain,
            stage=GrowthStage.COLONIZATION,
            batch="BATCH-001",
            organization="WeMush",
            custom={"temp": 72},
        )
        assert specimen.type == SpecimenType.SUBSTRATE
        assert specimen.strain is not None
        assert specimen.strain.name == "Blue Oyster"
        assert specimen.batch == "BATCH-001"

    def test_string_type_conversion(self) -> None:
        """Test that string type is converted to enum."""
        specimen = create_specimen(
            input_type="SUBSTRATE",
            species="Pleurotus ostreatus",
        )
        assert specimen.type == SpecimenType.SUBSTRATE

    def test_string_strain_expansion(self) -> None:
        """Test that string strain is expanded to Strain object."""
        specimen = create_specimen(
            input_type=SpecimenType.CULTURE,
            species="Pleurotus ostreatus",
            strain="Blue Oyster",
        )
        assert specimen.strain is not None
        assert specimen.strain.name == "Blue Oyster"

    def test_unique_ids(self) -> None:
        """Test that each specimen gets a unique ID."""
        ids = set()
        for _ in range(10):
            specimen = create_specimen(
                input_type=SpecimenType.CULTURE,
                species="Test",
            )
            ids.add(specimen.id)
        assert len(ids) == 10

    def test_invalid_type_raises(self) -> None:
        """Test that invalid type raises validation error."""
        with pytest.raises(WolsValidationError) as exc_info:
            create_specimen(
                input_type="INVALID",
                species="Pleurotus ostreatus",
            )
        assert "VALIDATION_ERROR" in str(exc_info.value)
        assert "INVALID" in str(exc_info.value)

    def test_empty_species_raises(self) -> None:
        """Test that empty species raises validation error."""
        with pytest.raises(WolsValidationError) as exc_info:
            create_specimen(
                input_type=SpecimenType.CULTURE,
                species="",
            )
        assert "VALIDATION_ERROR" in str(exc_info.value)
        assert "species" in str(exc_info.value).lower()

    def test_enum_type_passthrough(self) -> None:
        """Test that SpecimenType enum is used directly without conversion."""
        specimen = create_specimen(
            input_type=SpecimenType.SPAWN,
            species="Lentinula edodes",
        )
        assert specimen.type == SpecimenType.SPAWN

    def test_empty_strain_string_raises(self) -> None:
        """Test that empty strain string raises validation error."""
        with pytest.raises(WolsValidationError) as exc_info:
            create_specimen(
                input_type=SpecimenType.CULTURE,
                species="Pleurotus ostreatus",
                strain="",
            )
        assert "VALIDATION_ERROR" in str(exc_info.value)
        assert "strain" in str(exc_info.value).lower()

    def test_whitespace_strain_string_raises(self) -> None:
        """Test that whitespace-only strain string raises validation error."""
        with pytest.raises(WolsValidationError) as exc_info:
            create_specimen(
                input_type=SpecimenType.CULTURE,
                species="Pleurotus ostreatus",
                strain="   ",
            )
        assert "VALIDATION_ERROR" in str(exc_info.value)
        assert "strain" in str(exc_info.value).lower()

    def test_string_stage_conversion(self) -> None:
        """Test that string stage is converted to GrowthStage enum."""
        specimen = create_specimen(
            input_type=SpecimenType.SUBSTRATE,
            species="Pleurotus ostreatus",
            stage="COLONIZATION",
        )
        assert specimen.stage == GrowthStage.COLONIZATION

    def test_invalid_stage_string_raises(self) -> None:
        """Test that invalid stage string raises validation error."""
        with pytest.raises(WolsValidationError) as exc_info:
            create_specimen(
                input_type=SpecimenType.CULTURE,
                species="Pleurotus ostreatus",
                stage="INVALID_STAGE",
            )
        assert "VALIDATION_ERROR" in str(exc_info.value)
        assert "stage" in str(exc_info.value).lower()

    def test_enum_stage_passthrough(self) -> None:
        """Test that GrowthStage enum is used directly without conversion."""
        specimen = create_specimen(
            input_type=SpecimenType.SUBSTRATE,
            species="Pleurotus ostreatus",
            stage=GrowthStage.PRIMORDIA,
        )
        assert specimen.stage == GrowthStage.PRIMORDIA

    def test_empty_batch_raises(self) -> None:
        """Test that empty batch string raises validation error."""
        with pytest.raises(WolsValidationError) as exc_info:
            create_specimen(
                input_type=SpecimenType.CULTURE,
                species="Pleurotus ostreatus",
                batch="",
            )
        assert "VALIDATION_ERROR" in str(exc_info.value)
        assert "batch" in str(exc_info.value).lower()

    def test_whitespace_batch_raises(self) -> None:
        """Test that whitespace-only batch raises validation error."""
        with pytest.raises(WolsValidationError) as exc_info:
            create_specimen(
                input_type=SpecimenType.CULTURE,
                species="Pleurotus ostreatus",
                batch="   ",
            )
        assert "VALIDATION_ERROR" in str(exc_info.value)
        assert "batch" in str(exc_info.value).lower()

    def test_empty_organization_raises(self) -> None:
        """Test that empty organization string raises validation error."""
        with pytest.raises(WolsValidationError) as exc_info:
            create_specimen(
                input_type=SpecimenType.CULTURE,
                species="Pleurotus ostreatus",
                organization="",
            )
        assert "VALIDATION_ERROR" in str(exc_info.value)
        assert "organization" in str(exc_info.value).lower()

    def test_whitespace_organization_raises(self) -> None:
        """Test that whitespace-only organization raises validation error."""
        with pytest.raises(WolsValidationError) as exc_info:
            create_specimen(
                input_type=SpecimenType.CULTURE,
                species="Pleurotus ostreatus",
                organization="   ",
            )
        assert "VALIDATION_ERROR" in str(exc_info.value)
        assert "organization" in str(exc_info.value).lower()

    def test_empty_creator_raises(self) -> None:
        """Test that empty creator string raises validation error."""
        with pytest.raises(WolsValidationError) as exc_info:
            create_specimen(
                input_type=SpecimenType.CULTURE,
                species="Pleurotus ostreatus",
                creator="",
            )
        assert "VALIDATION_ERROR" in str(exc_info.value)
        assert "creator" in str(exc_info.value).lower()

    def test_whitespace_creator_raises(self) -> None:
        """Test that whitespace-only creator raises validation error."""
        with pytest.raises(WolsValidationError) as exc_info:
            create_specimen(
                input_type=SpecimenType.CULTURE,
                species="Pleurotus ostreatus",
                creator="   ",
            )
        assert "VALIDATION_ERROR" in str(exc_info.value)
        assert "creator" in str(exc_info.value).lower()

    def test_strain_object_passthrough(self) -> None:
        """Test that Strain object is used directly without conversion."""
        strain = Strain(name="King Blue", generation="2")
        specimen = create_specimen(
            input_type=SpecimenType.SPAWN,
            species="Pleurotus ostreatus",
            strain=strain,
        )
        assert specimen.strain is not None
        assert specimen.strain is strain
        assert specimen.strain.name == "King Blue"
        assert specimen.strain.generation == "2"


class TestNaiveCreated:
    """A ``created`` without a time zone is treated as UTC (WOLS 1.5.0)."""

    def test_create_specimen_treats_naive_created_as_utc(self) -> None:
        naive = datetime(2026, 11, 10, 9, 0, 0)
        with pytest.warns(WolsWarning, match="no time zone"):
            specimen = create_specimen(
                type=SpecimenType.CULTURE,
                species="Pleurotus ostreatus",
                created=naive,
            )
        assert specimen.created == naive.replace(tzinfo=UTC)
        data = specimen.to_dict()
        assert data["created"] == "2026-11-10T09:00:00+00:00"
        assert validate_specimen(specimen).valid

    def test_create_specimen_keeps_aware_created_without_warning(self) -> None:
        aware = datetime(2026, 11, 10, 9, 0, 0, tzinfo=timezone(timedelta(hours=-5)))
        with warnings.catch_warnings():
            warnings.simplefilter("error", WolsWarning)
            specimen = create_specimen(
                type=SpecimenType.CULTURE,
                species="Pleurotus ostreatus",
                created=aware,
            )
            data = specimen.to_dict()
        assert specimen.created == aware
        assert data["created"] == "2026-11-10T09:00:00-05:00"

    def test_to_dict_writes_naive_created_as_utc(self) -> None:
        specimen = Specimen(
            id="wemush:clx1a2b3c4d5e6f7g8h9i0j1",
            version=WOLS_VERSION,
            type=SpecimenType.CULTURE,
            species="Pleurotus ostreatus",
            created=datetime(2026, 11, 10, 9, 0, 0),
        )
        with pytest.warns(WolsWarning, match="no time zone"):
            data = specimen.to_dict()
        assert data["created"] == "2026-11-10T09:00:00+00:00"
