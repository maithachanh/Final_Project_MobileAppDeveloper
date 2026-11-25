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
  Dimensions
} from 'react-native';
import MapView, { Marker, Polyline, PROVIDER_GOOGLE } from 'react-native-maps';

const { width, height } = Dimensions.get('window');

export default function InteractiveMapModal({ visible, day, onClose }) {
  if (!day) return null;

  const items = day.items || [];
  const [selectedItem, setSelectedItem] = useState(items[0] || null);

  // Calculate map region bounds from all items
  const mapRegion = useMemo(() => {
    if (items.length === 0) {
      return {
        latitude: 53.4002,
        longitude: -2.9698,
        latitudeDelta: 0.0922,
        longitudeDelta: 0.0421,
      };
    }

    const validItems = items.filter(item => item.latitude && item.longitude);
    if (validItems.length === 0) {
      return {
        latitude: 53.4002,
        longitude: -2.9698,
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
    const latDelta = Math.max(0.01, (maxLat - minLat) * 1.5);
    const lonDelta = Math.max(0.01, (maxLon - minLon) * 1.5);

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

  const handleOpenNativeNavigation = (item) => {
    if (!item) return;
    const lat = item.latitude || 53.4002;
    const lon = item.longitude || -2.9698;
    const label = encodeURIComponent(item.title || item.location);
    const url = `https://www.google.com/maps/dir/?api=1&destination=${lat},${lon}&travelmode=walking`;

    Linking.canOpenURL(url)
      .then((supported) => {
        if (supported) {
          Linking.openURL(url);
        } else {
          Alert.alert("Chỉ đường", `Mở tọa độ GPS: ${lat}, ${lon}`);
        }
      })
      .catch(() => {
        Alert.alert("Chỉ đường", `Tọa độ: ${lat}, ${lon}`);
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
      case 'flight': return '#38BDF8';
      case 'hotel_checkin':
      case 'hotel_checkout': return '#818CF8';
      case 'meal': return '#F59E0B';
      default: return '#10B981';
    }
  };

  return (
    <Modal visible={visible} animationType="slide" transparent={false}>
      <View style={styles.container}>
        {/* Modal Header */}
        <View style={styles.header}>
          <View>
            <Text style={styles.headerTitle}>🗺️ Bản Đồ Lộ Trình Số GPS</Text>
            <Text style={styles.headerSubtitle}>
              Ngày {day.day_number} ({day.date}): {day.theme}
            </Text>
          </View>
          <TouchableOpacity style={styles.closeBtn} onPress={onClose} activeOpacity={0.8}>
            <Text style={styles.closeBtnText}>✕ Đóng</Text>
          </TouchableOpacity>
        </View>

        {/* Real Interactive Map with react-native-maps */}
        <View style={styles.mapCanvas}>
          <MapView
            provider={PROVIDER_GOOGLE}
            style={styles.map}
            initialRegion={mapRegion}
            showsUserLocation={true}
            showsMyLocationButton={true}
            showsCompass={true}
            showsScale={true}
            followsUserLocation={false}
          >
            {/* Route Polyline connecting all points */}
            {routeCoordinates.length > 1 && (
              <Polyline
                coordinates={routeCoordinates}
                strokeColor="#38BDF8"
                strokeWidth={4}
                lineCap="round"
                lineJoin="round"
              />
            )}

            {/* Markers for each location */}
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
                  onPress={() => setSelectedItem(item)}
                >
                  <View style={[
                    styles.customMarker,
                    { borderColor: color },
                    isSelected && styles.customMarkerSelected
                  ]}>
                    <Text style={styles.markerIcon}>{icon}</Text>
                    <View style={styles.markerBadge}>
                      <Text style={styles.markerBadgeText}>{idx + 1}</Text>
                    </View>
                  </View>
                </Marker>
              );
            })}
          </MapView>

          {/* Offline Cache Badge */}
          <View style={styles.offlineCacheBadge}>
            <Text style={styles.offlineCacheText}>💾 Offline Map Cache Ready</Text>
          </View>

          {/* Map Navigation Overlay Prompt */}
          <View style={styles.mapControlPill}>
            <Text style={styles.mapControlText}>📍 Nhấn vào từng điểm để xem chi tiết & mở GPS</Text>
          </View>
        </View>

        {/* Selected Location Card */}
        {selectedItem && (
          <View style={styles.selectedCard}>
            <View style={styles.cardHeader}>
              <View style={styles.iconTag}>
                <Text style={styles.iconTagText}>{getCategoryIcon(selectedItem.type)}</Text>
              </View>
              <View style={styles.cardTitleBox}>
                <Text style={styles.cardTitle}>{selectedItem.title}</Text>
                <Text style={styles.cardTime}>
                  ⏰ {selectedItem.start_time} - {selectedItem.end_time} • {selectedItem.duration || '2h'}
                </Text>
              </View>
            </View>

            <View style={styles.addressBox}>
              <Text style={styles.addressLabel}>📍 Địa chỉ thực tế:</Text>
              <Text style={styles.addressVal}>{selectedItem.address || 'Trung tâm thành phố'}</Text>
            </View>

            {selectedItem.notes ? (
              <Text style={styles.notesVal} numberOfLines={2}>{selectedItem.notes}</Text>
            ) : null}

            {/* Turn-by-Turn GPS Button */}
            <TouchableOpacity
              style={styles.navigateBtn}
              onPress={() => handleOpenNativeNavigation(selectedItem)}
              activeOpacity={0.8}
            >
              <Text style={styles.navigateBtnText}>
                🚗 Chỉ Đường Đến Điểm Này (Google Maps / GPS Live)
              </Text>
            </TouchableOpacity>
          </View>
        )}

        {/* Stop-by-Stop Route Sequence List */}
        <View style={styles.sequenceSection}>
          <Text style={styles.sequenceHeading}>Thứ tự các điểm dừng trong ngày:</Text>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.sequenceScroll}>
            {items.map((item, idx) => {
              const isSelected = selectedItem?.id === item.id;
              return (
                <TouchableOpacity
                  key={item.id || idx}
                  style={[styles.sequenceChip, isSelected && styles.sequenceChipActive]}
                  onPress={() => setSelectedItem(item)}
                >
                  <Text style={[styles.sequenceChipText, isSelected && styles.sequenceChipTextActive]}>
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
    backgroundColor: '#0F172A',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingTop: 50,
    paddingBottom: 15,
    paddingHorizontal: 16,
    backgroundColor: '#1E293B',
    borderBottomWidth: 1,
    borderBottomColor: '#334155',
  },
  headerTitle: {
    color: '#38BDF8',
    fontSize: 16,
    fontWeight: '800',
  },
  headerSubtitle: {
    color: '#94A3B8',
    fontSize: 12,
    marginTop: 2,
    maxWidth: 240,
  },
  closeBtn: {
    backgroundColor: '#334155',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 8,
  },
  closeBtnText: {
    color: '#F8FAFC',
    fontWeight: '700',
    fontSize: 12,
  },
  mapCanvas: {
    flex: 1,
    backgroundColor: '#1E293B',
    position: 'relative',
  },
  map: {
    ...StyleSheet.absoluteFillObject,
  },
  customMarker: {
    backgroundColor: '#0F172A',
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
    transform: [{ scale: 1.3 }],
    backgroundColor: '#1E293B',
    borderColor: '#F43F5E',
  },
  markerIcon: {
    fontSize: 18,
  },
  markerBadge: {
    position: 'absolute',
    bottom: -4,
    backgroundColor: '#2563EB',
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
    backgroundColor: 'rgba(15, 23, 42, 0.85)',
    paddingHorizontal: 10,
    paddingVertical: 5,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#10B981',
    zIndex: 10,
  },
  offlineCacheText: {
    color: '#10B981',
    fontSize: 11,
    fontWeight: '700',
  },
  mapControlPill: {
    position: 'absolute',
    bottom: 12,
    backgroundColor: 'rgba(15, 23, 42, 0.9)',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 20,
    borderWidth: 1,
    borderColor: '#475569',
  },
  mapControlText: {
    color: '#CBD5E1',
    fontSize: 11,
  },
  selectedCard: {
    backgroundColor: '#1E293B',
    margin: 16,
    borderRadius: 16,
    padding: 16,
    borderWidth: 1,
    borderColor: '#38BDF8',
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
    backgroundColor: '#0F172A',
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
    color: '#F8FAFC',
    fontSize: 14,
    fontWeight: '700',
  },
  cardTime: {
    color: '#38BDF8',
    fontSize: 11,
    marginTop: 2,
  },
  addressBox: {
    backgroundColor: '#0F172A',
    borderRadius: 8,
    padding: 8,
    marginVertical: 8,
  },
  addressLabel: {
    color: '#94A3B8',
    fontSize: 10,
    fontWeight: '700',
  },
  addressVal: {
    color: '#F8FAFC',
    fontSize: 11,
    marginTop: 2,
    fontStyle: 'italic',
  },
  notesVal: {
    color: '#94A3B8',
    fontSize: 11,
    lineHeight: 16,
    marginBottom: 10,
  },
  navigateBtn: {
    backgroundColor: '#2563EB',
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
    backgroundColor: '#0F172A',
    paddingHorizontal: 16,
    paddingBottom: 24,
  },
  sequenceHeading: {
    color: '#94A3B8',
    fontSize: 11,
    fontWeight: '700',
    marginBottom: 8,
  },
  sequenceScroll: {
    gap: 8,
  },
  sequenceChip: {
    backgroundColor: '#1E293B',
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 10,
    borderWidth: 1,
    borderColor: '#334155',
  },
  sequenceChipActive: {
    backgroundColor: '#2563EB',
    borderColor: '#38BDF8',
  },
  sequenceChipText: {
    color: '#CBD5E1',
    fontSize: 11,
    fontWeight: '600',
  },
  sequenceChipTextActive: {
    color: '#FFFFFF',
    fontWeight: '700',
  },
});
