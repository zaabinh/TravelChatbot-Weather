"""
Location Resolver Service
=========================

Resolves location names to geographic metadata including:
    - Province (canonical name)
    - RegionType (coastal, highland, lowland)
    - AreaType (urban, rural)

Uses rule-based mapping from geographical data and climate zones.

Architecture:
    Location name (user input)
        ↓
    Fuzzy match against known provinces
        ↓
    Lookup terrain from geographical data
        ↓
    Lookup area type from weather history
        ↓
    Return LocationMetadata

Design Note: Phase 4 Extension
    - resolve_location_by_latlon(lat, lon) uses Haversine distance
    - Future ML/GIS integration for reverse geocoding

Author: Backend Engineering Team
Version: 1.0.0
"""

import logging
import pandas as pd
from pathlib import Path
from typing import Dict, Tuple, Optional
from enum import Enum
from difflib import get_close_matches

from schemas.weather import RegionType, AreaType

logger = logging.getLogger(__name__)


class LocationMetadata:
    """Resolved location information"""
    
    def __init__(
        self,
        province: str,
        region: RegionType,
        area: AreaType
    ):
        self.province = province
        self.region = region
        self.area = area
    
    def __repr__(self):
        return (
            f"LocationMetadata(province='{self.province}', "
            f"region={self.region.value}, area={self.area.value})"
        )
    
    def to_dict(self):
        return {
            "province": self.province,
            "region": self.region.value,
            "area": self.area.value
        }


class LocationResolver:
    """Resolves user-provided location names to canonical metadata"""
    
    def __init__(self):
        """Initialize with geographical and area data"""
        self._province_to_region: Dict[str, RegionType] = {}
        self._province_to_area: Dict[str, AreaType] = {}
        self._all_provinces = set()
        
        self._load_data()
    
    def _load_data(self) -> None:
        """
        Load geographical data and build lookup tables.
        
        Loads from:
            - data/geographical_information.csv (terrain/region)
            - data/weather_vn_2125.csv (area type)
        """
        # Determine base path (handles various execution contexts)
        current_file = Path(__file__)
        app_dir = current_file.parent.parent
        data_dir = app_dir / "data"
        
        geo_file = data_dir / "geographical_information.csv"
        weather_file = data_dir / "weather_vn_2125.csv"
        
        # Load geographical data (terrain mapping)
        try:
            if geo_file.exists():
                geo_df = pd.read_csv(geo_file)
                
                for _, row in geo_df.iterrows():
                    province = row['location.name']
                    terrain = row['location.terrain']
                    
                    # Map terrain strings to RegionType
                    if 'ven biển' in terrain.lower() or 'biển' in terrain.lower():
                        region = RegionType.coastal
                    elif 'miền núi' in terrain.lower() or 'núi' in terrain.lower():
                        region = RegionType.highland
                    else:
                        region = RegionType.lowland
                    
                    self._province_to_region[province] = region
                    self._all_provinces.add(province)
                
                logger.info(
                    f"LocationResolver: Loaded {len(self._province_to_region)} "
                    "provinces from geographical data"
                )
            else:
                logger.warning(f"Geographical data not found: {geo_file}")
        
        except Exception as e:
            logger.error(f"Failed to load geographical data: {e}")
            raise
        
        # Load area type data (urban/rural)
        try:
            if weather_file.exists():
                weather_df = pd.read_csv(weather_file)
                
                for _, row in weather_df.iterrows():
                    province = row['location.name']
                    area_str = row['area']
                    
                    # Map area strings to AreaType
                    if area_str.lower() == 'urban' or area_str == 'Urban':
                        area = AreaType.urban
                    else:
                        area = AreaType.rural
                    
                    # Only store first occurrence
                    if province not in self._province_to_area:
                        self._province_to_area[province] = area
                
                logger.info(
                    f"LocationResolver: Loaded {len(self._province_to_area)} "
                    "provinces from weather data"
                )
            else:
                logger.warning(f"Weather data not found: {weather_file}")
                # Fallback: assign urban to all if no data
                for province in self._all_provinces:
                    self._province_to_area[province] = AreaType.rural
        
        except Exception as e:
            logger.error(f"Failed to load area data: {e}")
            # Non-fatal: continue with defaults
            for province in self._all_provinces:
                if province not in self._province_to_area:
                    self._province_to_area[province] = AreaType.rural
    
    def resolve(self, location_name: str) -> LocationMetadata:
        """
        Resolve a user-provided location name to canonical metadata.
        
        Args:
            location_name: Location name (province, city, or fuzzy match)
        
        Returns:
            LocationMetadata with province, region, and area
        
        Raises:
            ValueError: If location cannot be resolved
        
        Examples:
            >>> resolver = LocationResolver()
            >>> meta = resolver.resolve("Gia Lai")
            >>> meta.province
            'Gia Lai'
            >>> meta.region
            <RegionType.highland: 'highland'>
        """
        
        location_name = location_name.strip()
        
        # Exact match first
        if location_name in self._all_provinces:
            return self._build_metadata(location_name)
        
        # Fuzzy match (case-insensitive)
        matches = get_close_matches(
            location_name,
            self._all_provinces,
            n=1,
            cutoff=0.6  # Lower threshold for Vietnamese diacritics
        )
        
        if matches:
            canonical_province = matches[0]
            logger.info(
                f"LocationResolver: Fuzzy matched '{location_name}' "
                f"→ '{canonical_province}'"
            )
            return self._build_metadata(canonical_province)
        
        # No match found
        similar = get_close_matches(
            location_name,
            self._all_provinces,
            n=3,
            cutoff=0.6
        )
        
        suggestions = ", ".join(similar) if similar else "None"
        
        raise ValueError(
            f"Location '{location_name}' not found in database. "
            f"Similar: {suggestions}. "
            f"Available provinces: {len(self._all_provinces)}"
        )
    
    def _build_metadata(self, province: str) -> LocationMetadata:
        """
        Build metadata for a known province.
        
        Args:
            province: Canonical province name
        
        Returns:
            LocationMetadata with all fields populated
        
        Raises:
            KeyError: If province has incomplete metadata
        """
        region = self._province_to_region.get(province)
        area = self._province_to_area.get(province, AreaType.rural)
        
        if region is None:
            raise KeyError(
                f"Missing region data for province '{province}'. "
                "Corrupted geographical database."
            )
        
        return LocationMetadata(
            province=province,
            region=region,
            area=area
        )
    
    def list_provinces(self) -> list:
        """
        Get list of all known provinces.
        
        Returns:
            Sorted list of canonical province names
        """
        return sorted(self._all_provinces)


# Global resolver instance (lazy initialization)
_resolver_instance: Optional[LocationResolver] = None


def get_resolver() -> LocationResolver:
    """Get singleton LocationResolver instance"""
    global _resolver_instance
    if _resolver_instance is None:
        _resolver_instance = LocationResolver()
    return _resolver_instance


def resolve_location(location_name: str) -> LocationMetadata:
    """
    Resolve a location name to metadata.
    
    Convenience function using singleton resolver.
    
    Args:
        location_name: Location name to resolve
    
    Returns:
        LocationMetadata with province, region, area
    
    Raises:
        ValueError: If location not found
    
    Examples:
        >>> metadata = resolve_location("Gia Lai")
        >>> metadata.province
        'Gia Lai'
    """
    resolver = get_resolver()
    return resolver.resolve(location_name)


# ============================================================================
# PHASE 4: FUTURE EXTENSION - Haversine-based location resolution
# ============================================================================

def resolve_location_by_latlon(lat: float, lon: float) -> Tuple[LocationMetadata, float]:
    """
    (NOT YET IMPLEMENTED) Resolve location by coordinates using Haversine distance.
    
    Design Notes for Future Implementation:
        1. Load all province coordinates from geographical_information.csv
        2. Compute Haversine distance from (lat, lon) to each province center
        3. Find minimum distance province
        4. Return metadata + distance for confidence scoring
    
    Args:
        lat: Latitude (decimal degrees)
        lon: Longitude (decimal degrees)
    
    Returns:
        Tuple of (LocationMetadata, distance_km)
    
    Raises:
        NotImplementedError: Until ML/GIS team implements reverse geocoding
    
    TODO:
        - [ ] Implement Haversine distance calculation
        - [ ] Cache province center coordinates
        - [ ] Add confidence thresholds
        - [ ] Integrate with mapbox/openstreetmap API for fallback
        - [ ] Add unit tests with known coordinates
    
    Example (Future):
        >>> metadata, distance = resolve_location_by_latlon(12.67, 109.22)
        >>> metadata.province
        'Khánh Hòa'
        >>> distance
        2.5  # km
    """
    raise NotImplementedError(
        "Coordinate-based location resolution not yet implemented. "
        "TODO for Phase 4: Implement Haversine distance calculation "
        "and integrate with GIS systems."
    )


if __name__ == "__main__":
    # Test cases
    print("=" * 70)
    print("Location Resolver Test Suite")
    print("=" * 70)
    
    resolver = get_resolver()
    
    test_cases = [
        "Gia Lai",
        "TP. Hồ Chí Minh",
        "Khánh Hòa",
        "Ha Noi",  # Fuzzy match
    ]
    
    print(f"\nTotal provinces in database: {len(resolver.list_provinces())}\n")
    
    for location in test_cases:
        try:
            metadata = resolver.resolve(location)
            print(f"✓ {location:20} → {metadata}")
        except ValueError as e:
            print(f"✗ {location:20} → Error: {e}")
