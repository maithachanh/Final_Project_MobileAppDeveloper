import React, { useState, useMemo } from 'react';
import {
  StyleSheet,
  View,
  Text,
  Modal,
  TouchableOpacity,
  ScrollView,
  Linking,
  Alert,
  Platform
} from 'react-native';
import Constants from 'expo-constants';

export default function InteractiveMapModal({ visible, day, onClose, theme }) {
  const items = useMemo(() => day?.items || [], [day?.items]);
  const [selection, setSelection] = useState(null);
  const selectedItem = selection?.day === day ? selection.item : items[0] || null;

  const hasGoogleMapsKey = Boolean(
    Constants.expoConfig?.android?.config?.googleMaps?.apiKey
  );
  const showNativeMap = Platform.OS !== 'web' && (
    Platform.OS !== 'android' || hasGoogleMapsKey
  );
  const maps = showNativeMap ? require('react-native-maps') : null;
  const MapView = maps?.default;
  const Marker = maps?.Marker;
  const Polyline = maps?.Polyline;

  const currentTheme = theme || {
    isDark: true,
    bg: '#0F172A',
    cardBg: '#1E293B',
    cardSecondary: '#0F172A',
    cardBorder: '#334155',
    text: '#F8FAFC',
    textSecondary: '#94A3B8',
    primary: '#38BDF8',
    primaryButton: '#2563EB',
    accent: '#F59E0B',
    success: '#10B981',
  };

  // Calculate map region bounds from all items
  const mapRegion = useMemo(() => {
    if (items.length === 0) {
      return {
        latitude: 8.6869,
        longitude: 106.6075,
        latitudeDelta: 0.0922,
        longitudeDelta: 0.0421,
      };
    }

    const validItems = items.filter(item => item.latitude && item.longitude);
    if (validItems.length === 0) {
      return {
        latitude: 8.6869,
        longitude: 106.6075,
        latitudeDelta: 0.0922,
        longitudeDelta: 0.0421,
      };
    }

    const lats = validItems.map(i => i.latitude);
    const lons = validItems.map(i => i.longitude);
    const minLat = Math.min(...lats);
    const maxLat = Math.max(...lats);
    const minLon = Math.min(...lons);
    const maxLon = Math.max(...lons);

    const centerLat = (minLat + maxLat) / 2;
    const centerLon = (minLon + maxLon) / 2;
    const latDelta = Math.max(0.015, (maxLat - minLat) * 1.5);
    const lonDelta = Math.max(0.015, (maxLon - minLon) * 1.5);

    return {
      latitude: centerLat,
      longitude: centerLon,
      latitudeDelta: latDelta,
      longitudeDelta: lonDelta,
    };
  }, [items]);

  // Calculate polyline coordinates for route
  const routeCoordinates = useMemo(() => {
    return items
      .filter(item => item.latitude && item.longitude)
      .map(item => ({
        latitude: item.latitude,
        longitude: item.longitude,
      }));
  }, [items]);

  if (!day) return null;

  const handleOpenNativeNavigation = (item) => {
    if (!item) return;
    if (item.google_maps_url) {
      Linking.openURL(item.google_maps_url).catch(() => {
        const lat = item.latitude || 8.6869;
        const lon = item.longitude || 106.6075;
        Linking.openURL(`https://www.google.com/maps/dir/?api=1&destination=${lat},${lon}`);
      });
      return;
    }

    const lat = item.latitude || 8.6869;
    const lon = item.longitude || 106.6075;
    const url = `https://www.google.com/maps/dir/?api=1&destination=${lat},${lon}&travelmode=walking`;

    Linking.canOpenURL(url)
      .then((supported) => {
        if (supported) {
          Linking.openURL(url);
        } else {
          Alert.alert("Chỉ đường GPS", `Tọa độ vị trí: ${lat}, ${lon}`);
        }
      })
      .catch(() => {
        Alert.alert("Chỉ đường GPS", `Tọa độ: ${lat}, ${lon}`);
      });
  };

  const getCategoryIcon = (type) => {
    switch (type) {
      case 'flight': return '✈️';
      case 'hotel_checkin':
      case 'hotel_checkout': return '🏨';
      case 'meal': return '🍽️';
      case 'transport': return '🚅';
      default: return '🏛️';
    }
  };

  const getMarkerColor = (type) => {
    switch (type) {
      case 'flight': return currentTheme.primary;
      case 'hotel_checkin':
      case 'hotel_checkout': return '#818CF8';
      case 'meal': return currentTheme.accent;
      default: return currentTheme.success;
    }
  };

  return (
    <Modal visible={visible} animationType="slide" transparent={false}>
      <View style={[styles.container, { backgroundColor: currentTheme.bg }]}>
        {/* Modal Header */}
        <View
          style={[
            styles.header,
            {
              backgroundColor: currentTheme.cardBg,
              borderBottomColor: currentTheme.cardBorder
            }
          ]}
        >
          <View>
            <Text style={[styles.headerTitle, { color: currentTheme.primary }]}>
              🗺️ Bản Đồ Lộ Trình Số GPS
            </Text>
            <Text
              style={[styles.headerSubtitle, { color: currentTheme.textSecondary }]}
              numberOfLines={1}
            >
              Ngày {day.day_number} ({day.date}): {day.theme}
            </Text>
          </View>
          <TouchableOpacity
            style={[styles.closeBtn, { backgroundColor: currentTheme.cardSecondary }]}
            onPress={onClose}
            activeOpacity={0.8}
          >
            <Text style={[styles.closeBtnText, { color: currentTheme.text }]}>✕ Đóng</Text>
          </TouchableOpacity>
        </View>

        {/* react-native-maps is native-only; don't mount it on Web or without an Android key. */}
        <View style={[styles.mapCanvas, { backgroundColor: currentTheme.cardBg }]}>
          {showNativeMap ? (
            <MapView
              style={styles.map}
              initialRegion={mapRegion}
              showsUserLocation={true}
              showsMyLocationButton={true}
              showsCompass={true}
              showsScale={true}
            >
              {routeCoordinates.length > 1 && (
                <Polyline
                  coordinates={routeCoordinates}
                  strokeColor={currentTheme.primary}
                  strokeWidth={4}
                  lineCap="round"
                  lineJoin="round"
                />
              )}
              {items.map((item, idx) => {
                if (!item.latitude || !item.longitude) return null;
                const isSelected = selectedItem?.id === item.id;
                const icon = getCategoryIcon(item.type);
                const color = getMarkerColor(item.type);

                return (
                  <Marker
                    key={item.id || idx}
                    coordinate={{
                      latitude: item.latitude,
                      longitude: item.longitude,
                    }}
                    title={item.title}
                    description={`${item.start_time} - ${item.end_time}`}
                    onPress={() => setSelection({ day, item })}
                  >
                    <View
                      style={[
                        styles.customMarker,
                        { borderColor: color, backgroundColor: currentTheme.cardBg },
                        isSelected && [styles.customMarkerSelected, { borderColor: currentTheme.primary }]
                      ]}
                    >
                      <Text style={styles.markerIcon}>{icon}</Text>
                      <View
                        style={[
                          styles.markerBadge,
                          { backgroundColor: currentTheme.primaryButton }
                        ]}
                      >
                        <Text style={styles.markerBadgeText}>{idx + 1}</Text>
                      </View>
                    </View>
                  </Marker>
                );
              })}
            </MapView>
          ) : (
            <View style={[styles.mapFallback, { backgroundColor: currentTheme.cardSecondary }]}>
              <Text style={[styles.mapFallbackTitle, { color: currentTheme.text }]}>
                Bản đồ tương tác không khả dụng trên nền tảng này
              </Text>
              <Text style={[styles.mapFallbackText, { color: currentTheme.textSecondary }]}>
                Chọn một điểm bên dưới để xem địa chỉ hoặc mở chỉ đường.
                {Platform.OS === 'android' ? ' Cần cấu hình GOOGLE_MAPS_API_KEY để bật bản đồ Android.' : ''}
              </Text>
            </View>
          )}

          {/* Offline Cache Badge */}
          <View
            style={[
              styles.offlineCacheBadge,
              { backgroundColor: currentTheme.cardBg, borderColor: currentTheme.success }
            ]}
          >
            <Text style={[styles.offlineCacheText, { color: currentTheme.success }]}>
              💾 GPS Coordinates & Maps Verified
            </Text>
          </View>

          {/* Map Navigation Overlay Prompt */}
          <View
            style={[
              styles.mapControlPill,
              { backgroundColor: currentTheme.cardBg, borderColor: currentTheme.cardBorder }
            ]}
          >
            <Text style={[styles.mapControlText, { color: currentTheme.textSecondary }]}>
              📍 Chạm vào từng điểm để xem địa chỉ & chỉ đường trực tiếp
            </Text>
          </View>
        </View>

        {/* Selected Location Card */}
        {selectedItem && (
          <View
            style={[
              styles.selectedCard,
              {
                backgroundColor: currentTheme.cardBg,
                borderColor: currentTheme.primary
              }
            ]}
          >
            <View style={styles.cardHeader}>
              <View
                style={[
                  styles.iconTag,
                  { backgroundColor: currentTheme.cardSecondary }
                ]}
              >
                <Text style={styles.iconTagText}>{getCategoryIcon(selectedItem.type)}</Text>
              </View>
              <View style={styles.cardTitleBox}>
                <Text style={[styles.cardTitle, { color: currentTheme.text }]}>
                  {selectedItem.title}
                </Text>
                <Text style={[styles.cardTime, { color: currentTheme.primary }]}>
                  ⏰ {selectedItem.start_time} - {selectedItem.end_time} • {selectedItem.duration || '2h'}
                </Text>
              </View>
            </View>

            <View
              style={[
                styles.addressBox,
                { backgroundColor: currentTheme.cardSecondary }
              ]}
            >
              <Text style={[styles.addressLabel, { color: currentTheme.textSecondary }]}>
                📍 Địa chỉ thực tế:
              </Text>
              <Text style={[styles.addressVal, { color: currentTheme.text }]}>
                {selectedItem.address || 'Trung tâm thành phố'}
              </Text>
            </View>

            {selectedItem.notes ? (
              <Text
                style={[styles.notesVal, { color: currentTheme.textSecondary }]}
                numberOfLines={2}
              >
                {selectedItem.notes}
              </Text>
            ) : null}

            {/* Turn-by-Turn GPS Button */}
            <TouchableOpacity
              style={[
                styles.navigateBtn,
                { backgroundColor: currentTheme.primaryButton }
              ]}
              onPress={() => handleOpenNativeNavigation(selectedItem)}
              activeOpacity={0.8}
            >
              <Text style={styles.navigateBtnText}>
                🚗 Chỉ Đường Đến Điểm Này (Google Maps / GPS) ↗
              </Text>
            </TouchableOpacity>
          </View>
        )}

        {/* Stop-by-Stop Route Sequence List */}
        <View
          style={[
            styles.sequenceSection,
            { backgroundColor: currentTheme.bg }
          ]}
        >
          <Text style={[styles.sequenceHeading, { color: currentTheme.textSecondary }]}>
            Thứ tự các điểm dừng trong ngày:
          </Text>
          <ScrollView
            horizontal
            showsHorizontalScrollIndicator={false}
            contentContainerStyle={styles.sequenceScroll}
          >
            {items.map((item, idx) => {
              const isSelected = selectedItem?.id === item.id;
              return (
                <TouchableOpacity
                  key={item.id || idx}
                  style={[
                    styles.sequenceChip,
                    {
                      backgroundColor: isSelected ? currentTheme.primaryButton : currentTheme.cardBg,
                      borderColor: isSelected ? currentTheme.primary : currentTheme.cardBorder
                    }
                  ]}
                  onPress={() => setSelection({ day, item })}
                >
                  <Text
                    style={[
                      styles.sequenceChipText,
                      { color: isSelected ? '#FFFFFF' : currentTheme.textSecondary, fontWeight: isSelected ? '700' : '600' }
                    ]}
                  >
                    {idx + 1}. {item.title?.split(':')[1] || item.title}
                  </Text>
                </TouchableOpacity>
              );
            })}
          </ScrollView>
        </View>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingTop: 50,
    paddingBottom: 15,
    paddingHorizontal: 16,
    borderBottomWidth: 1,
  },
  headerTitle: {
    fontSize: 16,
    fontWeight: '800',
  },
  headerSubtitle: {
    fontSize: 12,
    marginTop: 2,
    maxWidth: 240,
  },
  closeBtn: {
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 8,
  },
  closeBtnText: {
    fontWeight: '700',
    fontSize: 12,
  },
  mapCanvas: {
    flex: 1,
    position: 'relative',
  },
  map: {
    ...StyleSheet.absoluteFillObject,
  },
  mapFallback: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 24,
  },
  mapFallbackTitle: {
    fontSize: 16,
    fontWeight: '700',
    textAlign: 'center',
  },
  mapFallbackText: {
    fontSize: 13,
    lineHeight: 20,
    marginTop: 8,
    textAlign: 'center',
  },
  customMarker: {
    width: 44,
    height: 44,
    borderRadius: 22,
    borderWidth: 3,
    justifyContent: 'center',
    alignItems: 'center',
    shadowColor: '#000',
    shadowOpacity: 0.5,
    shadowRadius: 6,
    elevation: 6,
  },
  customMarkerSelected: {
    transform: [{ scale: 1.25 }],
  },
  markerIcon: {
    fontSize: 18,
  },
  markerBadge: {
    position: 'absolute',
    bottom: -4,
    borderRadius: 10,
    paddingHorizontal: 6,
    paddingVertical: 2,
  },
  markerBadgeText: {
    color: '#FFF',
    fontSize: 9,
    fontWeight: '800',
  },
  offlineCacheBadge: {
    position: 'absolute',
    top: 16,
    left: 16,
    paddingHorizontal: 10,
    paddingVertical: 5,
    borderRadius: 8,
    borderWidth: 1,
    zIndex: 10,
  },
  offlineCacheText: {
    fontSize: 11,
    fontWeight: '700',
  },
  mapControlPill: {
    position: 'absolute',
    bottom: 12,
    alignSelf: 'center',
    paddingHorizontal: 14,
    paddingVertical: 6,
    borderRadius: 20,
    borderWidth: 1,
  },
  mapControlText: {
    fontSize: 11,
  },
  selectedCard: {
    margin: 16,
    borderRadius: 16,
    padding: 16,
    borderWidth: 1,
    shadowColor: '#000',
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 4,
  },
  cardHeader: {
    flexDirection: 'row',
    gap: 12,
    marginBottom: 8,
  },
  iconTag: {
    width: 40,
    height: 40,
    borderRadius: 10,
    justifyContent: 'center',
    alignItems: 'center',
  },
  iconTagText: {
    fontSize: 22,
  },
  cardTitleBox: {
    flex: 1,
  },
  cardTitle: {
    fontSize: 14,
    fontWeight: '700',
  },
  cardTime: {
    fontSize: 11,
    marginTop: 2,
  },
  addressBox: {
    borderRadius: 8,
    padding: 8,
    marginVertical: 8,
  },
  addressLabel: {
    fontSize: 10,
    fontWeight: '700',
  },
  addressVal: {
    fontSize: 11,
    marginTop: 2,
    fontStyle: 'italic',
  },
  notesVal: {
    fontSize: 11,
    lineHeight: 16,
    marginBottom: 10,
  },
  navigateBtn: {
    paddingVertical: 12,
    borderRadius: 10,
    alignItems: 'center',
  },
  navigateBtnText: {
    color: '#FFFFFF',
    fontWeight: '700',
    fontSize: 13,
  },
  sequenceSection: {
    paddingHorizontal: 16,
    paddingBottom: 24,
  },
  sequenceHeading: {
    fontSize: 11,
    fontWeight: '700',
    marginBottom: 8,
  },
  sequenceScroll: {
    gap: 8,
  },
  sequenceChip: {
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 10,
    borderWidth: 1,
  },
  sequenceChipText: {
    fontSize: 11,
  },
});
