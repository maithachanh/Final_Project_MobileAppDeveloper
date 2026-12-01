import React, { useState } from 'react';
import {
  StyleSheet,
  View,
  Text,
  TextInput,
  Modal,
  ScrollView,
  TouchableOpacity,
  Alert,
  Linking,
  ActivityIndicator
} from 'react-native';
import { API_BASE_URL } from '../constants/api';
import InteractiveMapModal from './InteractiveMapModal';
import PaymentCheckoutModal from './PaymentCheckoutModal';

export default function ItinerarySection({
  itinerary,
  sessionId,
  strings,
  onBackToChat,
  onItineraryUpdate,
  theme
}) {
  const [expandedDay, setExpandedDay] = useState(1);
  const [showMapModal, setShowMapModal] = useState(false);
  const [showPaymentModal, setShowPaymentModal] = useState(false);
  const [isPaid, setIsPaid] = useState(false);
  const [editingDay, setEditingDay] = useState(null);
  const [draftItems, setDraftItems] = useState([]);
  const [isSavingDay, setIsSavingDay] = useState(false);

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

  if (!itinerary || !itinerary.days || itinerary.days.length === 0) {
    return (
      <View style={[styles.emptyContainer, { backgroundColor: currentTheme.bg }]}>
        <Text style={styles.emptyIcon}>🗺️</Text>
        <Text style={[styles.emptyTitle, { color: currentTheme.text }]}>Chưa có lịch trình</Text>
        <Text style={[styles.emptySubtitle, { color: currentTheme.textSecondary }]}>
          {strings.noItineraryYet}
        </Text>
        <TouchableOpacity
          style={[styles.backToChatBtn, { backgroundColor: currentTheme.primaryButton }]}
          onPress={onBackToChat}
        >
          <Text style={styles.backToChatBtnText}>👉 Chuyển Sang Khung Chat Để Lập Tour</Text>
        </TouchableOpacity>
      </View>
    );
  }

  const {
    origin,
    destination,
    start_date,
    end_date,
    duration_days,
    budget_in_vnd,
    actual_total_cost_vnd,
    user_declared_budget,
    user_currency,
    outbound_flight,
    return_flight,
    hotel,
    days,
    cost_breakdown
  } = itinerary;

  const handleDownloadPdf = () => {
    const pdfUrl = `${API_BASE_URL}/api/v1/trips/session/${encodeURIComponent(sessionId)}/pdf`;
    Alert.alert(
      "📄 Xuất Hồ Sơ PDF",
      `Đường dẫn tải tài liệu lịch trình đầy đủ:\n${pdfUrl}\n\nBạn có muốn mở tài liệu PDF ngay không?`,
      [
        { text: "Đóng", style: "cancel" },
        { 
          text: "Mở PDF", 
          onPress: () => {
            Linking.openURL(pdfUrl).catch(() => {
              Alert.alert("Thông báo", `Vui lòng truy cập trình duyệt tại: ${pdfUrl}`);
            });
          } 
        }
      ]
    );
  };

  const handleOpenGoogleMaps = (url, name) => {
    if (url) {
      Linking.openURL(url).catch(() => {
        Alert.alert("Google Maps", `Không thể mở đường dẫn: ${url}`);
      });
    } else if (name) {
      const gUrl = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(name)}`;
      Linking.openURL(gUrl);
    }
  };

  const handleEditDay = (day) => {
    setEditingDay(day);
    setDraftItems((day.items || []).map((item, index) => ({
      ...item,
      id: item.id || `DAY-${day.day_number}-ITEM-${index}`,
    })));
  };

  const handleSaveDay = async () => {
    if (!sessionId || !editingDay) {
      Alert.alert('Không thể lưu', 'Không tìm thấy phiên lịch trình hiện tại.');
      return;
    }

    setIsSavingDay(true);
    try {
      const response = await fetch(
        `${API_BASE_URL}/api/v1/trips/session/${encodeURIComponent(sessionId)}/days/${editingDay.day_number}`,
        {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ theme: editingDay.theme, items: draftItems }),
        }
      );
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || `HTTP ${response.status}`);
      }
      onItineraryUpdate?.(data.itinerary);
      setEditingDay(null);
      Alert.alert('Đã lưu', data.message || 'Lịch trình đã được cập nhật.');
    } catch (error) {
      Alert.alert('Không thể lưu lịch trình', error.message || 'Vui lòng thử lại.');
    } finally {
      setIsSavingDay(false);
    }
  };

  const updateDraftItem = (itemId, field, value) => {
    setDraftItems((items) => items.map((item) =>
      item.id === itemId ? { ...item, [field]: value } : item
    ));
  };

  return (
    <ScrollView
      style={[styles.container, { backgroundColor: currentTheme.bg }]}
      contentContainerStyle={styles.content}
    >
      {/* 1. Header Overview Card */}
      <View
        style={[
          styles.cardHeader,
          {
            backgroundColor: currentTheme.cardBg,
            borderColor: currentTheme.cardBorder
          }
        ]}
      >
        <View style={styles.routeRow}>
          <Text style={[styles.cityName, { color: currentTheme.primary }]}>{origin}</Text>
          <Text style={[styles.routeArrow, { color: currentTheme.textSecondary }]}>✈️ ➔</Text>
          <Text style={[styles.cityName, { color: currentTheme.primary }]}>{destination}</Text>
        </View>
        <Text style={[styles.dateDuration, { color: currentTheme.textSecondary }]}>
          📅 {start_date} đến {end_date} • <Text style={styles.highlightBadge}>{duration_days} Ngày</Text>
        </Text>

        <View
          style={[
            styles.budgetRow,
            {
              backgroundColor: currentTheme.cardSecondary,
              borderColor: currentTheme.cardBorder
            }
          ]}
        >
          <View style={styles.budgetItem}>
            <Text style={[styles.budgetLabel, { color: currentTheme.textSecondary }]}>
              Ngân sách đặt ra
            </Text>
            <Text style={[styles.budgetValue, { color: currentTheme.text }]}>
              {user_declared_budget?.toLocaleString()} {user_currency}
            </Text>
            <Text style={[styles.budgetValueSub, { color: currentTheme.textSecondary }]}>
              ≈ {budget_in_vnd?.toLocaleString()} ₫
            </Text>
          </View>
          <View style={[styles.budgetDivider, { backgroundColor: currentTheme.cardBorder }]} />
          <View style={styles.budgetItem}>
            <Text style={[styles.budgetLabel, { color: currentTheme.textSecondary }]}>
              Dự toán thực tế
            </Text>
            <Text style={[styles.actualValue, { color: currentTheme.success }]}>
              {actual_total_cost_vnd?.toLocaleString()} ₫
            </Text>
            <Text style={[styles.actualValueSub, { color: currentTheme.success }]}>
              Tiết kiệm: {Math.max(0, budget_in_vnd - actual_total_cost_vnd)?.toLocaleString()} ₫
            </Text>
          </View>
        </View>

        {/* Action Buttons */}
        <View style={styles.actionRow}>
          <TouchableOpacity
            style={[styles.pdfButton, { backgroundColor: currentTheme.primary }]}
            onPress={handleDownloadPdf}
            activeOpacity={0.8}
          >
            <Text style={styles.pdfButtonText}>📄 Xuất PDF</Text>
          </TouchableOpacity>
          <TouchableOpacity
            style={[
              styles.mapButton,
              {
                backgroundColor: currentTheme.cardSecondary,
                borderColor: currentTheme.primary
              }
            ]}
            onPress={() => setShowMapModal(true)}
            activeOpacity={0.8}
          >
            <Text style={[styles.mapButtonText, { color: currentTheme.primary }]}>
              🗺️ Bản Đồ GPS
            </Text>
          </TouchableOpacity>
          <TouchableOpacity
            style={[
              styles.bookingButton,
              isPaid && styles.bookingButtonConfirmed,
              { backgroundColor: isPaid ? currentTheme.success : '#059669' }
            ]}
            onPress={() => setShowPaymentModal(true)}
            activeOpacity={0.8}
          >
            <Text style={styles.bookingButtonText}>
              {isPaid ? '✓ Đã Thanh Toán' : '💳 Thanh Toán'}
            </Text>
          </TouchableOpacity>
        </View>

        {/* AI Fatigue & Weather Critique Warning Banner */}
        {itinerary.critique?.has_warnings && (
          <View
            style={[
              styles.critiqueBanner,
              {
                backgroundColor: currentTheme.cardSecondary,
                borderColor: currentTheme.accent
              }
            ]}
          >
            <Text style={[styles.critiqueTitle, { color: currentTheme.accent }]}>
              🛡️ Phản Biện Từ AI Fatigue & Weather Agent:
            </Text>
            {itinerary.critique.warnings?.map((w, idx) => (
              <Text key={`w-${idx}`} style={styles.critiqueWarnText}>{w}</Text>
            ))}
            {itinerary.critique.suggestions?.map((s, idx) => (
              <Text
                key={`s-${idx}`}
                style={[styles.critiqueSuggText, { color: currentTheme.primary }]}
              >
                {s}
              </Text>
            ))}
          </View>
        )}
      </View>

      {/* 2. Flight Information Card */}
      {outbound_flight && (
        <View
          style={[
            styles.card,
            {
              backgroundColor: currentTheme.cardBg,
              borderColor: currentTheme.cardBorder
            }
          ]}
        >
          <Text style={[styles.cardTitle, { color: currentTheme.text }]}>
            ✈️ {strings.flightDetails}
          </Text>
          <View
            style={[
              styles.flightBox,
              {
                backgroundColor: currentTheme.cardSecondary,
                borderColor: currentTheme.cardBorder
              }
            ]}
          >
            <View style={styles.flightHeader}>
              <Text style={[styles.airlineName, { color: currentTheme.primary }]}>
                {outbound_flight.airline}
              </Text>
              <Text style={[styles.flightCode, { color: currentTheme.textSecondary }]}>
                {outbound_flight.flight_number}
              </Text>
            </View>

            <View style={styles.flightRoute}>
              <View style={styles.flightPoint}>
                <Text style={[styles.airportCode, { color: currentTheme.text }]}>
                  {outbound_flight.origin.iata}
                </Text>
                <Text
                  style={[styles.airportName, { color: currentTheme.textSecondary }]}
                  numberOfLines={2}
                >
                  {outbound_flight.origin.airport}
                </Text>
                <Text style={[styles.flightTime, { color: currentTheme.textSecondary }]}>
                  {outbound_flight.origin.departure_time}
                </Text>
              </View>

              <View style={styles.flightMid}>
                <Text style={[styles.flightDurationText, { color: currentTheme.primary }]}>
                  {outbound_flight.flight_duration_formatted}
                </Text>
                <View style={[styles.flightLine, { backgroundColor: currentTheme.primary }]} />
                <Text style={[styles.flightStops, { color: currentTheme.textSecondary }]}>
                  {outbound_flight.stops > 0
                    ? `${outbound_flight.stops} điểm dừng (${outbound_flight.transit_city})`
                    : 'Bay thẳng'}
                </Text>
              </View>

              <View style={styles.flightPoint}>
                <Text style={[styles.airportCode, { color: currentTheme.text }]}>
                  {outbound_flight.destination.iata}
                </Text>
                <Text
                  style={[styles.airportName, { color: currentTheme.textSecondary }]}
                  numberOfLines={2}
                >
                  {outbound_flight.destination.airport}
                </Text>
                <Text style={[styles.flightTime, { color: currentTheme.textSecondary }]}>
                  {outbound_flight.destination.arrival_time} {outbound_flight.destination.days_offset_text}
                </Text>
              </View>
            </View>

            <Text
              style={[
                styles.flightCost,
                { color: currentTheme.success, borderTopColor: currentTheme.cardBorder }
              ]}
            >
              Chi phí vé máy bay: {outbound_flight.total_price_vnd?.toLocaleString()} ₫ (Khoảng cách: {outbound_flight.distance_km?.toLocaleString()} km)
            </Text>
          </View>
        </View>
      )}

      {/* 3. Hotel Information Card */}
      {hotel && (
        <View
          style={[
            styles.card,
            {
              backgroundColor: currentTheme.cardBg,
              borderColor: currentTheme.cardBorder
            }
          ]}
        >
          <Text style={[styles.cardTitle, { color: currentTheme.text }]}>
            🏨 {strings.hotelDetails}
          </Text>
          <Text style={[styles.hotelName, { color: currentTheme.primary }]}>
            {hotel.name}
          </Text>
          <Text style={styles.hotelRating}>
            ⭐ {hotel.stars} Sao • Đánh giá {hotel.rating}/5.0
          </Text>
          
          <View
            style={[
              styles.addressBox,
              { backgroundColor: currentTheme.cardSecondary }
            ]}
          >
            <Text style={[styles.addressLabel, { color: currentTheme.textSecondary }]}>
              📍 Địa chỉ thực tế:
            </Text>
            <Text style={[styles.addressText, { color: currentTheme.text }]}>
              {hotel.address}
            </Text>
            {/* Google Maps link for Hotel */}
            <TouchableOpacity
              style={styles.gmapsHotelLink}
              onPress={() => handleOpenGoogleMaps(hotel.google_maps_url, hotel.name)}
              activeOpacity={0.8}
            >
              <Text style={[styles.gmapsHotelLinkText, { color: currentTheme.primary }]}>
                🗺️ Xem khách sạn trên Google Maps ↗
              </Text>
            </TouchableOpacity>
          </View>

          <View style={styles.amenitiesRow}>
            {hotel.amenities?.map((am, i) => (
              <View
                key={i}
                style={[
                  styles.amenityChip,
                  { backgroundColor: currentTheme.cardSecondary }
                ]}
              >
                <Text style={[styles.amenityText, { color: currentTheme.textSecondary }]}>
                  • {am}
                </Text>
              </View>
            ))}
          </View>

          <Text style={[styles.hotelCost, { color: currentTheme.success }]}>
            Chi phí lưu trú ({hotel.nights} đêm): {hotel.total_stay_cost_vnd?.toLocaleString()} ₫
          </Text>
        </View>
      )}

      {/* 4. Day-by-Day Detailed Schedule */}
      <View
        style={[
          styles.card,
          {
            backgroundColor: currentTheme.cardBg,
            borderColor: currentTheme.cardBorder
          }
        ]}
      >
        <Text style={[styles.cardTitle, { color: currentTheme.text }]}>
          📅 {strings.daySchedule} ({days.length} Ngày)
        </Text>
        
        {days.map((day) => {
          const isExpanded = expandedDay === day.day_number;
          return (
            <View
              key={day.day_number}
              style={[
                styles.dayAccordion,
                {
                  backgroundColor: currentTheme.cardSecondary,
                  borderColor: currentTheme.cardBorder
                }
              ]}
            >
              <TouchableOpacity
                style={[
                  styles.dayHeader,
                  { backgroundColor: currentTheme.cardBg }
                ]}
                onPress={() => setExpandedDay(isExpanded ? null : day.day_number)}
                activeOpacity={0.7}
              >
                <View style={styles.dayHeaderLeft}>
                  <Text
                    style={[
                      styles.dayBadge,
                      { backgroundColor: currentTheme.primaryButton }
                    ]}
                  >
                    Ngày {day.day_number}
                  </Text>
                  <Text style={[styles.dayDate, { color: currentTheme.textSecondary }]}>
                    ({day.date})
                  </Text>
                  <Text
                    style={[styles.dayTheme, { color: currentTheme.text }]}
                    numberOfLines={1}
                  >
                    {day.theme}
                  </Text>
                </View>
                <Text style={[styles.expandIcon, { color: currentTheme.textSecondary }]}>
                  {isExpanded ? '▲' : '▼'}
                </Text>
              </TouchableOpacity>

              {isExpanded && (
                <View style={styles.dayBody}>
                  <TouchableOpacity
                    style={[styles.editDayButton, { backgroundColor: currentTheme.primaryButton }]}
                    onPress={() => handleEditDay(day)}
                    activeOpacity={0.8}
                  >
                    <Text style={styles.editDayButtonText}>✏️ Sửa lịch trình ngày này</Text>
                  </TouchableOpacity>
                  {day.items.map((item, idx) => (
                    <View key={idx} style={styles.timelineItem}>
                      <View style={styles.timelineTimeCol}>
                        <Text style={[styles.itemTime, { color: currentTheme.primary }]}>
                          {item.start_time}
                        </Text>
                        <Text style={[styles.itemTimeSub, { color: currentTheme.textSecondary }]}>
                          {item.end_time}
                        </Text>
                      </View>

                      <View style={styles.timelineDivider}>
                        <View
                          style={[
                            styles.timelineDot,
                            { backgroundColor: currentTheme.primaryButton }
                          ]}
                        />
                        <View
                          style={[
                            styles.timelineLine,
                            { backgroundColor: currentTheme.cardBorder }
                          ]}
                        />
                      </View>

                      <View
                        style={[
                          styles.itemCard,
                          {
                            backgroundColor: currentTheme.cardBg,
                            borderColor: currentTheme.cardBorder,
                            borderWidth: 1
                          }
                        ]}
                      >
                        <Text style={[styles.itemTitle, { color: currentTheme.text }]}>
                          {item.title}
                        </Text>
                        <View style={styles.itemAddressRow}>
                          <Text style={styles.itemAddressIcon}>📍</Text>
                          <Text
                            style={[styles.itemAddress, { color: currentTheme.textSecondary }]}
                          >
                            {item.address}
                          </Text>
                        </View>
                        {item.notes ? (
                          <Text
                            style={[styles.itemNotes, { color: currentTheme.textSecondary }]}
                          >
                            {item.notes}
                          </Text>
                        ) : null}

                        {/* Direct Google Maps Lookup Button */}
                        <TouchableOpacity
                          style={[
                            styles.gmapsItemBtn,
                            { backgroundColor: currentTheme.cardSecondary }
                          ]}
                          onPress={() => handleOpenGoogleMaps(item.google_maps_url, item.location || item.title)}
                          activeOpacity={0.7}
                        >
                          <Text style={[styles.gmapsItemBtnText, { color: currentTheme.primary }]}>
                            🗺️ Tra cứu trên Google Maps ↗
                          </Text>
                        </TouchableOpacity>

                        <Text style={[styles.itemCost, { color: currentTheme.success }]}>
                          Dự toán: {item.estimated_cost_vnd?.toLocaleString()} ₫
                        </Text>
                      </View>
                    </View>
                  ))}
                </View>
              )}
            </View>
          );
        })}

        {/* Modals */}
        <Modal
          visible={!!editingDay}
          animationType="slide"
          transparent={false}
          onRequestClose={() => setEditingDay(null)}
        >
          <View style={[styles.editModal, { backgroundColor: currentTheme.bg }]}>
            <View style={styles.editModalHeader}>
              <Text style={[styles.editModalTitle, { color: currentTheme.text }]}>
                Sửa lịch trình ngày {editingDay?.day_number}
              </Text>
              <TouchableOpacity onPress={() => setEditingDay(null)} disabled={isSavingDay}>
                <Text style={[styles.editModalClose, { color: currentTheme.primary }]}>Đóng</Text>
              </TouchableOpacity>
            </View>
            <ScrollView contentContainerStyle={styles.editModalContent}>
              <TextInput
                style={[styles.editInput, { color: currentTheme.text, borderColor: currentTheme.cardBorder }]}
                value={editingDay?.theme || ''}
                onChangeText={(themeText) => setEditingDay((day) => ({ ...day, theme: themeText }))}
                placeholder="Chủ đề trong ngày"
                placeholderTextColor={currentTheme.textSecondary}
              />
              {draftItems.map((item) => (
                <View
                  key={item.id}
                  style={[styles.editItemCard, { backgroundColor: currentTheme.cardBg, borderColor: currentTheme.cardBorder }]}
                >
                  <TextInput
                    style={[styles.editInput, { color: currentTheme.text, borderColor: currentTheme.cardBorder }]}
                    value={item.title}
                    onChangeText={(value) => updateDraftItem(item.id, 'title', value)}
                    placeholder="Tên hoạt động"
                    placeholderTextColor={currentTheme.textSecondary}
                  />
                  <TextInput
                    style={[styles.editInput, { color: currentTheme.text, borderColor: currentTheme.cardBorder }]}
                    value={item.address}
                    onChangeText={(value) => updateDraftItem(item.id, 'address', value)}
                    placeholder="Địa chỉ"
                    placeholderTextColor={currentTheme.textSecondary}
                  />
                  <TextInput
                    style={[styles.editInput, styles.editNotesInput, { color: currentTheme.text, borderColor: currentTheme.cardBorder }]}
                    value={item.notes || ''}
                    onChangeText={(value) => updateDraftItem(item.id, 'notes', value)}
                    placeholder="Ghi chú"
                    placeholderTextColor={currentTheme.textSecondary}
                    multiline
                  />
                  <TouchableOpacity
                    style={styles.removeItemButton}
                    onPress={() => setDraftItems((items) => items.filter((draft) => draft.id !== item.id))}
                  >
                    <Text style={styles.removeItemText}>Xóa hoạt động</Text>
                  </TouchableOpacity>
                </View>
              ))}
              <TouchableOpacity
                style={[styles.addItemButton, { borderColor: currentTheme.primary }]}
                onPress={() => setDraftItems((items) => [...items, {
                  id: `CUSTOM-${Date.now()}`,
                  title: '',
                  type: 'attraction',
                  start_time: '09:00',
                  end_time: '11:00',
                  location: '',
                  address: '',
                  estimated_cost_vnd: 0,
                  notes: '',
                }])}
              >
                <Text style={[styles.addItemText, { color: currentTheme.primary }]}>+ Thêm hoạt động</Text>
              </TouchableOpacity>
              <TouchableOpacity
                style={[styles.saveDayButton, { backgroundColor: currentTheme.primaryButton }]}
                onPress={handleSaveDay}
                disabled={isSavingDay}
              >
                {isSavingDay ? (
                  <ActivityIndicator color="#FFFFFF" />
                ) : (
                  <Text style={styles.editDayButtonText}>Lưu thay đổi</Text>
                )}
              </TouchableOpacity>
            </ScrollView>
          </View>
        </Modal>
        <InteractiveMapModal
          visible={showMapModal}
          day={days[expandedDay - 1] || days[0]}
          onClose={() => setShowMapModal(false)}
          theme={currentTheme}
        />

        <PaymentCheckoutModal
          visible={showPaymentModal}
          bookingData={{
            booking_id: `BKG-${destination?.slice(0, 3).toUpperCase()}-88219`,
            total_cost: actual_total_cost_vnd || 25000000
          }}
          sessionId={sessionId}
          onClose={() => setShowPaymentModal(false)}
          onPaymentSuccess={() => {
            setIsPaid(true);
            setShowPaymentModal(false);
          }}
          theme={currentTheme}
        />
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  content: {
    padding: 16,
    paddingBottom: 40,
    gap: 16,
  },
  editDayButton: {
    alignSelf: 'flex-start',
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 8,
    marginBottom: 10,
  },
  editDayButtonText: {
    color: '#FFFFFF',
    fontSize: 13,
    fontWeight: '700',
  },
  editModal: {
    flex: 1,
    paddingTop: 50,
  },
  editModalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 16,
    paddingBottom: 12,
    borderBottomWidth: 1,
    borderBottomColor: '#334155',
  },
  editModalTitle: {
    fontSize: 17,
    fontWeight: '700',
  },
  editModalClose: {
    fontWeight: '700',
    fontSize: 14,
  },
  editModalContent: {
    padding: 16,
    paddingBottom: 36,
    gap: 12,
  },
  editItemCard: {
    borderWidth: 1,
    borderRadius: 12,
    padding: 12,
    gap: 8,
  },
  editInput: {
    minHeight: 44,
    borderWidth: 1,
    borderRadius: 8,
    paddingHorizontal: 10,
    paddingVertical: 8,
    fontSize: 14,
  },
  editNotesInput: {
    minHeight: 72,
    textAlignVertical: 'top',
  },
  removeItemButton: {
    alignSelf: 'flex-end',
    paddingVertical: 6,
  },
  removeItemText: {
    color: '#F87171',
    fontWeight: '600',
  },
  addItemButton: {
    alignItems: 'center',
    paddingVertical: 12,
    borderWidth: 1,
    borderRadius: 10,
    borderStyle: 'dashed',
  },
  addItemText: {
    fontWeight: '700',
  },
  saveDayButton: {
    minHeight: 48,
    alignItems: 'center',
    justifyContent: 'center',
    borderRadius: 10,
  },
  emptyContainer: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    padding: 24,
  },
  emptyIcon: {
    fontSize: 54,
    marginBottom: 16,
  },
  emptyTitle: {
    fontSize: 18,
    fontWeight: '700',
    marginBottom: 8,
  },
  emptySubtitle: {
    fontSize: 14,
    textAlign: 'center',
    lineHeight: 20,
    marginBottom: 20,
  },
  backToChatBtn: {
    paddingVertical: 12,
    paddingHorizontal: 20,
    borderRadius: 12,
  },
  backToChatBtnText: {
    color: '#FFFFFF',
    fontWeight: '700',
    fontSize: 13,
  },
  cardHeader: {
    borderRadius: 16,
    padding: 16,
    borderWidth: 1,
  },
  routeRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 12,
    marginBottom: 8,
  },
  cityName: {
    fontSize: 18,
    fontWeight: '800',
  },
  routeArrow: {
    fontSize: 16,
  },
  dateDuration: {
    fontSize: 13,
    textAlign: 'center',
    marginBottom: 16,
  },
  highlightBadge: {
    color: '#10B981',
    fontWeight: '700',
  },
  budgetRow: {
    flexDirection: 'row',
    borderRadius: 12,
    padding: 14,
    justifyContent: 'space-around',
    marginBottom: 16,
    borderWidth: 1,
  },
  budgetItem: {
    alignItems: 'center',
  },
  budgetDivider: {
    width: 1,
  },
  budgetLabel: {
    fontSize: 11,
    marginBottom: 4,
  },
  budgetValue: {
    fontSize: 14,
    fontWeight: '700',
  },
  budgetValueSub: {
    fontSize: 11,
  },
  actualValue: {
    fontSize: 14,
    fontWeight: '800',
  },
  actualValueSub: {
    fontSize: 11,
  },
  actionRow: {
    flexDirection: 'row',
    gap: 8,
  },
  pdfButton: {
    flex: 1,
    paddingVertical: 10,
    borderRadius: 10,
    alignItems: 'center',
  },
  pdfButtonText: {
    color: '#FFFFFF',
    fontWeight: '700',
    fontSize: 12,
  },
  mapButton: {
    flex: 1,
    paddingVertical: 10,
    borderRadius: 10,
    alignItems: 'center',
    borderWidth: 1,
  },
  mapButtonText: {
    fontWeight: '700',
    fontSize: 12,
  },
  bookingButton: {
    flex: 1,
    paddingVertical: 10,
    borderRadius: 10,
    alignItems: 'center',
  },
  bookingButtonConfirmed: {
    backgroundColor: '#10B981',
  },
  bookingButtonText: {
    color: '#FFFFFF',
    fontWeight: '700',
    fontSize: 12,
  },
  critiqueBanner: {
    marginTop: 14,
    borderRadius: 10,
    padding: 12,
    borderWidth: 1,
  },
  critiqueTitle: {
    fontSize: 12,
    fontWeight: '800',
    marginBottom: 4,
  },
  critiqueWarnText: {
    color: '#F59E0B',
    fontSize: 11,
    lineHeight: 16,
    marginBottom: 2,
  },
  critiqueSuggText: {
    fontSize: 11,
    lineHeight: 16,
    marginTop: 2,
  },
  card: {
    borderRadius: 16,
    padding: 16,
    borderWidth: 1,
  },
  cardTitle: {
    fontSize: 15,
    fontWeight: '800',
    marginBottom: 12,
  },
  flightBox: {
    borderRadius: 12,
    padding: 12,
    borderWidth: 1,
  },
  flightHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 10,
  },
  airlineName: {
    fontWeight: '700',
    fontSize: 13,
  },
  flightCode: {
    fontSize: 12,
  },
  flightRoute: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 10,
  },
  flightPoint: {
    flex: 1,
  },
  airportCode: {
    fontSize: 16,
    fontWeight: '800',
  },
  airportName: {
    fontSize: 10,
    lineHeight: 13,
  },
  flightTime: {
    fontSize: 11,
    marginTop: 4,
  },
  flightMid: {
    flex: 1,
    alignItems: 'center',
    paddingHorizontal: 6,
  },
  flightDurationText: {
    fontSize: 11,
    fontWeight: '700',
  },
  flightLine: {
    height: 2,
    width: '100%',
    marginVertical: 4,
  },
  flightStops: {
    fontSize: 10,
    textAlign: 'center',
  },
  flightCost: {
    fontSize: 12,
    fontWeight: '600',
    borderTopWidth: 1,
    paddingTop: 8,
  },
  hotelName: {
    fontSize: 16,
    fontWeight: '700',
  },
  hotelRating: {
    color: '#F59E0B',
    fontSize: 12,
    marginTop: 2,
    marginBottom: 8,
  },
  addressBox: {
    padding: 10,
    borderRadius: 8,
    marginBottom: 8,
  },
  addressLabel: {
    fontSize: 11,
    fontWeight: '700',
  },
  addressText: {
    fontSize: 12,
    marginTop: 2,
  },
  gmapsHotelLink: {
    marginTop: 6,
    paddingVertical: 4,
  },
  gmapsHotelLinkText: {
    fontSize: 12,
    fontWeight: '700',
  },
  amenitiesRow: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 6,
    marginBottom: 8,
  },
  amenityChip: {
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 8,
  },
  amenityText: {
    fontSize: 11,
  },
  hotelCost: {
    fontSize: 12,
    fontWeight: '600',
  },
  dayAccordion: {
    borderRadius: 12,
    marginBottom: 10,
    overflow: 'hidden',
    borderWidth: 1,
  },
  dayHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 14,
  },
  dayHeaderLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    flex: 1,
  },
  dayBadge: {
    color: '#FFFFFF',
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 8,
    fontSize: 11,
    fontWeight: '700',
  },
  dayDate: {
    fontSize: 12,
  },
  dayTheme: {
    fontSize: 12,
    fontWeight: '600',
    flex: 1,
  },
  expandIcon: {
    fontSize: 12,
    marginLeft: 6,
  },
  dayBody: {
    padding: 14,
    gap: 12,
  },
  timelineItem: {
    flexDirection: 'row',
  },
  timelineTimeCol: {
    width: 50,
  },
  itemTime: {
    fontSize: 12,
    fontWeight: '700',
  },
  itemTimeSub: {
    fontSize: 10,
  },
  timelineDivider: {
    alignItems: 'center',
    width: 20,
  },
  timelineDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    marginTop: 4,
  },
  timelineLine: {
    width: 2,
    flex: 1,
    marginVertical: 2,
  },
  itemCard: {
    flex: 1,
    padding: 10,
    borderRadius: 10,
  },
  itemTitle: {
    fontSize: 13,
    fontWeight: '700',
    marginBottom: 4,
  },
  itemAddressRow: {
    flexDirection: 'row',
    gap: 4,
    marginBottom: 4,
  },
  itemAddressIcon: {
    fontSize: 12,
  },
  itemAddress: {
    fontSize: 11,
    flex: 1,
    fontStyle: 'italic',
  },
  itemNotes: {
    fontSize: 11,
    lineHeight: 16,
    marginBottom: 6,
  },
  gmapsItemBtn: {
    paddingVertical: 5,
    paddingHorizontal: 8,
    borderRadius: 6,
    marginBottom: 6,
    alignSelf: 'flex-start',
  },
  gmapsItemBtnText: {
    fontSize: 11,
    fontWeight: '700',
  },
  itemCost: {
    fontSize: 11,
    fontWeight: '600',
  },
});
