/**
 * List of all Vietnam provinces/cities with geographic information
 * Used for location search and resolution
 */

import { Location } from "@/types";

export const VIETNAM_LOCATIONS: Location[] = [
  // Red River Delta
  { id: "hanoi", name: "Hà Nội", region: "red_river_delta", latitude: 21.0285, longitude: 105.8542, area_type: "urban" },
  { id: "hai_phong", name: "Hải Phòng", region: "red_river_delta", latitude: 20.8449, longitude: 106.6881, area_type: "urban" },
  { id: "hai_duong", name: "Hải Dương", region: "red_river_delta", latitude: 20.9431, longitude: 106.3304, area_type: "rural" },
  { id: "hung_yen", name: "Hưng Yên", region: "red_river_delta", latitude: 20.6553, longitude: 105.9268, area_type: "rural" },
  { id: "bac_ninh", name: "Bắc Ninh", region: "red_river_delta", latitude: 21.1857, longitude: 105.9889, area_type: "rural" },
  { id: "bac_giang", name: "Bắc Giang", region: "red_river_delta", latitude: 21.2766, longitude: 106.1939, area_type: "rural" },

  // Northeast
  { id: "quang_ninh", name: "Quảng Ninh", region: "northeast", latitude: 21.0054, longitude: 107.2637, area_type: "coastal" },
  { id: "hai_phong", name: "Hải Phòng (NE)", region: "northeast", latitude: 20.8449, longitude: 106.6881, area_type: "coastal" },
  { id: "lang_son", name: "Lạng Sơn", region: "northeast", latitude: 21.8544, longitude: 106.7607, area_type: "mountainous" },
  { id: "cao_bang", name: "Cao Bằng", region: "northeast", latitude: 22.6760, longitude: 105.8844, area_type: "mountainous" },

  // Northwest
  { id: "lao_cai", name: "Lào Cai", region: "northwest", latitude: 22.3402, longitude: 103.9754, area_type: "mountainous" },
  { id: "sapa", name: "Sa Pa", region: "northwest", latitude: 22.3412, longitude: 103.8438, area_type: "mountainous" },
  { id: "yen_bai", name: "Yên Bái", region: "northwest", latitude: 21.7200, longitude: 104.9107, area_type: "mountainous" },
  { id: "son_la", name: "Sơn La", region: "northwest", latitude: 21.3260, longitude: 103.9236, area_type: "mountainous" },
  { id: "dien_bien", name: "Điện Biên", region: "northwest", latitude: 21.3869, longitude: 103.0251, area_type: "mountainous" },

  // North Central
  { id: "thanh_hoa", name: "Thanh Hóa", region: "north_central", latitude: 19.8062, longitude: 105.7845, area_type: "coastal" },
  { id: "nghe_an", name: "Nghệ An", region: "north_central", latitude: 19.1910, longitude: 104.7855, area_type: "coastal" },
  { id: "ha_tinh", name: "Hà Tĩnh", region: "north_central", latitude: 18.3427, longitude: 105.8980, area_type: "coastal" },
  { id: "quang_binh", name: "Quảng Bình", region: "north_central", latitude: 17.4748, longitude: 106.5980, area_type: "coastal" },

  // Central Highlands
  { id: "dak_lak", name: "Đắk Lắk", region: "central_highlands", latitude: 12.6667, longitude: 108.0333, area_type: "rural" },
  { id: "dak_nong", name: "Đắk Nông", region: "central_highlands", latitude: 12.0667, longitude: 107.7000, area_type: "rural" },
  { id: "gia_lai", name: "Gia Lai", region: "central_highlands", latitude: 13.9808, longitude: 107.9815, area_type: "rural" },
  { id: "kon_tum", name: "Kon Tum", region: "central_highlands", latitude: 14.3500, longitude: 107.9750, area_type: "mountainous" },
  { id: "lam_dong", name: "Lâm Đồng", region: "central_highlands", latitude: 11.9465, longitude: 108.4422, area_type: "mountainous" },

  // South Central Coast
  { id: "quang_nam", name: "Quảng Nam", region: "south_central_coast", latitude: 15.3394, longitude: 108.7889, area_type: "coastal" },
  { id: "quang_ngai", name: "Quảng Ngãi", region: "south_central_coast", latitude: 15.1200, longitude: 108.8000, area_type: "coastal" },
  { id: "binh_dinh", name: "Bình Định", region: "south_central_coast", latitude: 14.0938, longitude: 108.9896, area_type: "coastal" },
  { id: "phu_yen", name: "Phú Yên", region: "south_central_coast", latitude: 13.0992, longitude: 108.9983, area_type: "coastal" },
  { id: "khanh_hoa", name: "Khánh Hòa", region: "south_central_coast", latitude: 12.2554, longitude: 109.1908, area_type: "coastal" },
  { id: "da_nang", name: "Đà Nẵng", region: "south_central_coast", latitude: 16.0544, longitude: 107.5948, area_type: "coastal" },
  { id: "ninh_thuan", name: "Ninh Thuận", region: "south_central_coast", latitude: 11.6261, longitude: 108.9899, area_type: "coastal" },

  // Southern
  { id: "binh_thuan", name: "Bình Thuận", region: "southern", latitude: 11.0961, longitude: 107.8708, area_type: "coastal" },
  { id: "ho_chi_minh", name: "Thành phố Hồ Chí Minh", region: "southern", latitude: 10.7769, longitude: 106.7009, area_type: "urban" },
  { id: "dong_nai", name: "Đồng Nai", region: "southern", latitude: 10.9623, longitude: 107.3192, area_type: "rural" },
  { id: "ba_ria_vung_tau", name: "Bà Rịa - Vũng Tàu", region: "southern", latitude: 10.3477, longitude: 107.0650, area_type: "coastal" },
  { id: "long_an", name: "Long An", region: "southern", latitude: 10.5922, longitude: 106.0184, area_type: "rural" },
  { id: "tien_giang", name: "Tiền Giang", region: "southern", latitude: 10.3667, longitude: 106.3500, area_type: "rural" },
  { id: "ben_tre", name: "Bến Tre", region: "southern", latitude: 10.2417, longitude: 106.3763, area_type: "rural" },
  { id: "vinh_long", name: "Vĩnh Long", region: "southern", latitude: 9.8768, longitude: 105.9564, area_type: "rural" },
  { id: "can_tho", name: "Cần Thơ", region: "southern", latitude: 10.0379, longitude: 105.7869, area_type: "urban" },
  { id: "an_giang", name: "An Giang", region: "southern", latitude: 10.5517, longitude: 105.1272, area_type: "rural" },
  { id: "kien_giang", name: "Kiên Giang", region: "southern", latitude: 9.9747, longitude: 105.1348, area_type: "coastal" },
  { id: "ca_mau", name: "Cà Mau", region: "southern", latitude: 8.9719, longitude: 104.7504, area_type: "coastal" },
  { id: "soc_trang", name: "Sóc Trăng", region: "southern", latitude: 9.5968, longitude: 105.9633, area_type: "coastal" },
  { id: "bac_lieu", name: "Bạc Liêu", region: "southern", latitude: 9.2863, longitude: 105.7237, area_type: "coastal" },
];

/**
 * Search for locations by name with fuzzy matching
 */
export function searchLocations(query: string): Location[] {
  if (!query.trim()) return VIETNAM_LOCATIONS;

  const lowercaseQuery = query.toLowerCase();
  const results = VIETNAM_LOCATIONS.filter((location) =>
    location.name.toLowerCase().includes(lowercaseQuery)
  );

  return results.length > 0 ? results : VIETNAM_LOCATIONS;
}

/**
 * Get location by ID
 */
export function getLocationById(id: string): Location | undefined {
  return VIETNAM_LOCATIONS.find((location) => location.id === id);
}

/**
 * Get location by name (exact match)
 */
export function getLocationByName(name: string): Location | undefined {
  return VIETNAM_LOCATIONS.find((location) =>
    location.name.toLowerCase() === name.toLowerCase()
  );
}
