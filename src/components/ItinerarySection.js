import React, { useState } from 'react';
import {
  StyleSheet,
  View,
  Text,
  ScrollView,
  TouchableOpacity,
  Alert,
  Linking
} from 'react-native';
import { API_BASE_URL } from '../constants/api';
import InteractiveMapModal from './InteractiveMapModal';
import PaymentCheckoutModal from './PaymentCheckoutModal';

export default function ItinerarySection({ itinerary, strings, onBackToChat }) {
  const [expandedDay, setExpandedDay] = useState(1);
  const [showMapModal, setShowMapModal] = useState(false);
  const [showPaymentModal, setShowPaymentModal] = useState(false);
  const [isPaid, setIsPaid] = useState(false);

  if (!itinerary || !itinerary.days || itinerary.days.length === 0) {
    return (
      <View style={styles.emptyContainer}>
        <Text style={styles.emptyIcon}>🗺️</Text>
        <Text style={styles.emptyTitle}>Chưa có lịch trình</Text>
        <Text style={styles.emptySubtitle}>{strings.noItineraryYet}</Text>
        <TouchableOpacity style={styles.backToChatBtn} onPress={onBackToChat}>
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
    const pdfUrl = `${API_BASE_URL}/api/v1/trips/session/default_user_session/pdf`;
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

  const handleConfirmBooking = () => {
    setBookingConfirmed(true);
    Alert.alert(
      "🎉 Xác Nhận Booking Thành Công!",
      `Mã đặt tour: AGY-TRV-88719\nChuyến bay: ${outbound_flight?.airline || ''}\nKhách sạn: ${hotel?.name || ''}\n\nThông tin chi tiết đã được đồng bộ vào hệ thống. Chúc bạn có một chuyến đi tuyệt vời!`
    );
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      {/* 1. Header Overview Card */}
      <View style={styles.cardHeader}>
        <View style={styles.routeRow}>
          <Text style={styles.cityName}>{origin}</Text>
          <Text style={styles.routeArrow}>✈️ ➔</Text>
          <Text style={styles.cityName}>{destination}</Text>
        </View>
        <Text style={styles.dateDuration}>
          📅 {start_date} đến {end_date} • <Text style={styles.highlightBadge}>{duration_days} Ngày</Text>
        </Text>

        <View style={styles.budgetRow}>
          <View style={styles.budgetItem}>
            <Text style={styles.budgetLabel}>Ngân sách đặt ra</Text>
            <Text style={styles.budgetValue}>
              {user_declared_budget?.toLocaleString()} {user_currency}
            </Text>
            <Text style={styles.budgetValueSub}>
              ≈ {budget_in_vnd?.toLocaleString()} ₫
            </Text>
          </View>
          <View style={styles.budgetDivider} />
          <View style={styles.budgetItem}>
            <Text style={styles.budgetLabel}>Dự toán thực tế</Text>
            <Text style={styles.actualValue}>
              {actual_total_cost_vnd?.toLocaleString()} ₫
            </Text>
            <Text style={styles.actualValueSub}>
              Tiết kiệm: {Math.max(0, budget_in_vnd - actual_total_cost_vnd)?.toLocaleString()} ₫
            </Text>
          </View>
        </View>

        {/* Action Buttons */}
        <View style={styles.actionRow}>
          <TouchableOpacity style={styles.pdfButton} onPress={handleDownloadPdf} activeOpacity={0.8}>
            <Text style={styles.pdfButtonText}>📄 Xuất PDF</Text>
          </TouchableOpacity>
          <TouchableOpacity
            style={styles.mapButton}
            onPress={() => setShowMapModal(true)}
            activeOpacity={0.8}
          >
            <Text style={styles.mapButtonText}>🗺️ Bản Đồ GPS</Text>
          </TouchableOpacity>
          <TouchableOpacity
            style={[styles.bookingButton, isPaid && styles.bookingButtonConfirmed]}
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
          <View style={styles.critiqueBanner}>
            <Text style={styles.critiqueTitle}>🛡️ Phản Biện Từ AI Fatigue & Weather Agent:</Text>
            {itinerary.critique.warnings?.map((w, idx) => (
              <Text key={`w-${idx}`} style={styles.critiqueWarnText}>{w}</Text>
            ))}
            {itinerary.critique.suggestions?.map((s, idx) => (
              <Text key={`s-${idx}`} style={styles.critiqueSuggText}>{s}</Text>
            ))}
          </View>
        )}
      </View>

      {/* 2. Flight Information Card */}
      {outbound_flight && (
        <View style={styles.card}>
          <Text style={styles.cardTitle}>✈️ {strings.flightDetails}</Text>
          <View style={styles.flightBox}>
            <View style={styles.flightHeader}>
              <Text style={styles.airlineName}>{outbound_flight.airline}</Text>
              <Text style={styles.flightCode}>{outbound_flight.flight_number}</Text>
            </View>

            <View style={styles.flightRoute}>
              <View style={styles.flightPoint}>
                <Text style={styles.airportCode}>{outbound_flight.origin.iata}</Text>
                <Text style={styles.airportName} numberOfLines={2}>{outbound_flight.origin.airport}</Text>
                <Text style={styles.flightTime}>{outbound_flight.origin.departure_time}</Text>
              </View>

              <View style={styles.flightMid}>
                <Text style={styles.flightDurationText}>{outbound_flight.flight_duration_formatted}</Text>
                <View style={styles.flightLine} />
                <Text style={styles.flightStops}>
                  {outbound_flight.stops > 0 ? `${outbound_flight.stops} điểm dừng (${outbound_flight.transit_city})` : 'Bay thẳng'}
                </Text>
              </View>

              <View style={styles.flightPoint}>
                <Text style={styles.airportCode}>{outbound_flight.destination.iata}</Text>
                <Text style={styles.airportName} numberOfLines={2}>{outbound_flight.destination.airport}</Text>
                <Text style={styles.flightTime}>
                  {outbound_flight.destination.arrival_time} {outbound_flight.destination.days_offset_text}
                </Text>
              </View>
            </View>

            <Text style={styles.flightCost}>
              Chi phí vé máy bay: {outbound_flight.total_price_vnd?.toLocaleString()} ₫ (Khoảng cách: {outbound_flight.distance_km?.toLocaleString()} km)
            </Text>
          </View>
        </View>
      )}

      {/* 3. Hotel Information Card */}
      {hotel && (
        <View style={styles.card}>
          <Text style={styles.cardTitle}>🏨 {strings.hotelDetails}</Text>
          <Text style={styles.hotelName}>{hotel.name}</Text>
          <Text style={styles.hotelRating}>⭐ {hotel.stars} Sao • Đánh giá {hotel.rating}/5.0</Text>
          
          <View style={styles.addressBox}>
            <Text style={styles.addressLabel}>📍 Địa chỉ thực tế:</Text>
            <Text style={styles.addressText}>{hotel.address}</Text>
          </View>

          <View style={styles.amenitiesRow}>
            {hotel.amenities?.map((am, i) => (
              <View key={i} style={styles.amenityChip}>
                <Text style={styles.amenityText}>• {am}</Text>
              </View>
            ))}
          </View>

          <Text style={styles.hotelCost}>
            Chi phí lưu trú ({hotel.nights} đêm): {hotel.total_stay_cost_vnd?.toLocaleString()} ₫
          </Text>
        </View>
      )}

      {/* 4. Day-by-Day Detailed Schedule */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>📅 {strings.daySchedule} ({days.length} Ngày)</Text>
        
        {days.map((day) => {
          const isExpanded = expandedDay === day.day_number;
          return (
            <View key={day.day_number} style={styles.dayAccordion}>
              <TouchableOpacity
                style={styles.dayHeader}
                onPress={() => setExpandedDay(isExpanded ? null : day.day_number)}
                activeOpacity={0.7}
              >
                <View style={styles.dayHeaderLeft}>
                  <Text style={styles.dayBadge}>Ngày {day.day_number}</Text>
                  <Text style={styles.dayDate}>({day.date})</Text>
                  <Text style={styles.dayTheme} numberOfLines={1}>{day.theme}</Text>
                </View>
                <Text style={styles.expandIcon}>{isExpanded ? '▲' : '▼'}</Text>
              </TouchableOpacity>

              {isExpanded && (
                <View style={styles.dayBody}>
                  {day.items.map((item, idx) => (
                    <View key={idx} style={styles.timelineItem}>
                      <View style={styles.timelineTimeCol}>
                        <Text style={styles.itemTime}>{item.start_time}</Text>
                        <Text style={styles.itemTimeSub}>{item.end_time}</Text>
                      </View>

                      <View style={styles.timelineDivider}>
                        <View style={styles.timelineDot} />
                        <View style={styles.timelineLine} />
                      </View>

                      <View style={styles.itemCard}>
                        <Text style={styles.itemTitle}>{item.title}</Text>
                        <View style={styles.itemAddressRow}>
                          <Text style={styles.itemAddressIcon}>📍</Text>
                          <Text style={styles.itemAddress}>{item.address}</Text>
                        </View>
                        {item.notes ? (
                          <Text style={styles.itemNotes}>{item.notes}</Text>
                        ) : null}
                        <Text style={styles.itemCost}>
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
        <InteractiveMapModal
          visible={showMapModal}
          day={days[expandedDay - 1] || days[0]}
          onClose={() => setShowMapModal(false)}
        />

        <PaymentCheckoutModal
          visible={showPaymentModal}
          bookingData={{
            booking_id: `BKG-${destination?.slice(0, 3).toUpperCase()}-88219`,
            total_cost: actual_total_cost_vnd || 25000000
          }}
          onClose={() => setShowPaymentModal(false)}
          onPaymentSuccess={() => {
            setIsPaid(true);
            setShowPaymentModal(false);
          }}
        />
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0F172A',
  },
  content: {
    padding: 16,
    paddingBottom: 40,
    gap: 16,
  },
  emptyContainer: {
    flex: 1,
    backgroundColor: '#0F172A',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 24,
  },
  emptyIcon: {
    fontSize: 54,
    marginBottom: 16,
  },
  emptyTitle: {
    color: '#F8FAFC',
    fontSize: 18,
    fontWeight: '700',
    marginBottom: 8,
  },
  emptySubtitle: {
    color: '#94A3B8',
    fontSize: 14,
    textAlign: 'center',
    lineHeight: 20,
    marginBottom: 20,
  },
  backToChatBtn: {
    backgroundColor: '#2563EB',
    paddingHorizontal: 20,
    paddingVertical: 12,
    borderRadius: 12,
  },
  backToChatBtnText: {
    color: '#FFFFFF',
    fontWeight: '700',
    fontSize: 14,
  },
  cardHeader: {
    backgroundColor: '#1E293B',
    borderRadius: 16,
    padding: 18,
    borderWidth: 1,
    borderColor: '#334155',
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
    color: '#38BDF8',
  },
  routeArrow: {
    fontSize: 16,
    color: '#94A3B8',
  },
  dateDuration: {
    color: '#CBD5E1',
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
    backgroundColor: '#0F172A',
    borderRadius: 12,
    padding: 14,
    justifyContent: 'space-around',
    marginBottom: 16,
  },
  budgetItem: {
    alignItems: 'center',
  },
  budgetDivider: {
    width: 1,
    backgroundColor: '#334155',
  },
  budgetLabel: {
    color: '#94A3B8',
    fontSize: 11,
    marginBottom: 4,
  },
  budgetValue: {
    color: '#F8FAFC',
    fontSize: 14,
    fontWeight: '700',
  },
  budgetValueSub: {
    color: '#64748B',
    fontSize: 11,
  },
  actualValue: {
    color: '#10B981',
    fontSize: 14,
    fontWeight: '800',
  },
  actualValueSub: {
    color: '#059669',
    fontSize: 11,
  },
  actionRow: {
    flexDirection: 'row',
    gap: 8,
  },
  pdfButton: {
    flex: 1,
    backgroundColor: '#0284C7',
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
    backgroundColor: '#334155',
    paddingVertical: 10,
    borderRadius: 10,
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#38BDF8',
  },
  mapButtonText: {
    color: '#38BDF8',
    fontWeight: '700',
    fontSize: 12,
  },
  bookingButton: {
    flex: 1,
    backgroundColor: '#059669',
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
    backgroundColor: '#0F172A',
    borderRadius: 10,
    padding: 12,
    borderWidth: 1,
    borderColor: '#F59E0B',
  },
  critiqueTitle: {
    color: '#F59E0B',
    fontSize: 12,
    fontWeight: '800',
    marginBottom: 4,
  },
  critiqueWarnText: {
    color: '#FCD34D',
    fontSize: 11,
    lineHeight: 16,
    marginBottom: 2,
  },
  critiqueSuggText: {
    color: '#38BDF8',
    fontSize: 11,
    lineHeight: 16,
    marginTop: 2,
  },
  card: {
    backgroundColor: '#1E293B',
    borderRadius: 16,
    padding: 16,
    borderWidth: 1,
    borderColor: '#334155',
  },
  cardTitle: {
    fontSize: 15,
    fontWeight: '800',
    color: '#F8FAFC',
    marginBottom: 12,
  },
  flightBox: {
    backgroundColor: '#0F172A',
    borderRadius: 12,
    padding: 12,
    borderWidth: 1,
    borderColor: '#334155',
  },
  flightHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 10,
  },
  airlineName: {
    color: '#38BDF8',
    fontWeight: '700',
    fontSize: 13,
  },
  flightCode: {
    color: '#94A3B8',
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
    color: '#F8FAFC',
    fontSize: 16,
    fontWeight: '800',
  },
  airportName: {
    color: '#94A3B8',
    fontSize: 10,
    lineHeight: 13,
  },
  flightTime: {
    color: '#CBD5E1',
    fontSize: 11,
    marginTop: 4,
  },
  flightMid: {
    flex: 1,
    alignItems: 'center',
    paddingHorizontal: 6,
  },
  flightDurationText: {
    color: '#38BDF8',
    fontSize: 11,
    fontWeight: '700',
  },
  flightLine: {
    height: 2,
    backgroundColor: '#38BDF8',
    width: '100%',
    marginVertical: 4,
  },
  flightStops: {
    color: '#94A3B8',
    fontSize: 10,
    textAlign: 'center',
  },
  flightCost: {
    color: '#10B981',
    fontSize: 12,
    fontWeight: '600',
    borderTopWidth: 1,
    borderTopColor: '#1E293B',
    paddingTop: 8,
  },
  hotelName: {
    color: '#38BDF8',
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
    backgroundColor: '#0F172A',
    padding: 10,
    borderRadius: 8,
    marginBottom: 8,
  },
  addressLabel: {
    color: '#94A3B8',
    fontSize: 11,
    fontWeight: '700',
  },
  addressText: {
    color: '#F8FAFC',
    fontSize: 12,
    marginTop: 2,
  },
  amenitiesRow: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 6,
    marginBottom: 8,
  },
  amenityChip: {
    backgroundColor: '#0F172A',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 8,
  },
  amenityText: {
    color: '#94A3B8',
    fontSize: 11,
  },
  hotelCost: {
    color: '#10B981',
    fontSize: 12,
    fontWeight: '600',
  },
  dayAccordion: {
    backgroundColor: '#0F172A',
    borderRadius: 12,
    marginBottom: 10,
    overflow: 'hidden',
    borderWidth: 1,
    borderColor: '#334155',
  },
  dayHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 14,
    backgroundColor: '#1E293B',
  },
  dayHeaderLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    flex: 1,
  },
  dayBadge: {
    backgroundColor: '#2563EB',
    color: '#FFFFFF',
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 8,
    fontSize: 11,
    fontWeight: '700',
  },
  dayDate: {
    color: '#94A3B8',
    fontSize: 12,
  },
  dayTheme: {
    color: '#F8FAFC',
    fontSize: 12,
    fontWeight: '600',
    flex: 1,
  },
  expandIcon: {
    color: '#94A3B8',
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
    color: '#38BDF8',
    fontSize: 12,
    fontWeight: '700',
  },
  itemTimeSub: {
    color: '#64748B',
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
    backgroundColor: '#2563EB',
    marginTop: 4,
  },
  timelineLine: {
    width: 2,
    flex: 1,
    backgroundColor: '#334155',
    marginVertical: 2,
  },
  itemCard: {
    flex: 1,
    backgroundColor: '#1E293B',
    padding: 10,
    borderRadius: 10,
  },
  itemTitle: {
    color: '#F8FAFC',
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
    color: '#94A3B8',
    fontSize: 11,
    flex: 1,
    fontStyle: 'italic',
  },
  itemNotes: {
    color: '#CBD5E1',
    fontSize: 11,
    lineHeight: 16,
    marginBottom: 4,
  },
  itemCost: {
    color: '#10B981',
    fontSize: 11,
    fontWeight: '600',
  },
});
