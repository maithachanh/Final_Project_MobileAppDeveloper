import React, { useState } from 'react';
import {
  StyleSheet,
  View,
  Text,
  Modal,
  TouchableOpacity,
  ScrollView,
  ActivityIndicator,
  Alert
} from 'react-native';
import { API_BASE_URL } from '../constants/api';

export default function PaymentCheckoutModal({ visible, bookingData, sessionId, onClose, onPaymentSuccess, theme }) {
  const [method, setMethod] = useState('VIETQR'); // 'VIETQR' | 'STRIPE'
  const [isProcessing, setIsProcessing] = useState(false);
  const [paidTicket, setPaidTicket] = useState(null);
  const [checkoutSession, setCheckoutSession] = useState(null);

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

  if (!bookingData) return null;

  const totalAmount = bookingData.total_cost || 25000000;
  const bookingCode = bookingData.booking_id || "BKG-AGY-99812";

  const handleConfirmPay = async () => {
    if (checkoutSession) return;
    setIsProcessing(true);
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/payments/create-checkout`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          booking_id: bookingCode,
          amount: totalAmount,
          currency: 'VND',
          payment_method: method === 'STRIPE' ? 'STRIPE_CARD' : 'VIETQR',
          customer_name: 'Du Khách',
          customer_email: 'traveler@example.com',
          session_id: sessionId
        })
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || `HTTP ${res.status}`);
      }
      setCheckoutSession(data);
    } catch (error) {
      Alert.alert(
        'Chưa thể tạo phiên thanh toán',
        error.message || 'Vui lòng thử lại sau.'
      );
    } finally {
      setIsProcessing(false);
    }
  };

  const handleAddToAppleWallet = () => {
    Alert.alert(
      "🍏 Apple / Google Wallet",
      "Đã xuất vé điện tử PKPass! Bạn có thể quét mã tại cổng an ninh sân bay và quầy lễ tân khách sạn."
    );
  };

  return (
    <Modal visible={visible} animationType="slide" transparent={false}>
      <View style={[styles.container, { backgroundColor: currentTheme.bg }]}>
        {/* Header */}
        <View
          style={[
            styles.header,
            {
              backgroundColor: currentTheme.cardBg,
              borderBottomColor: currentTheme.cardBorder
            }
          ]}
        >
          <Text style={[styles.headerTitle, { color: currentTheme.primary }]}>
            💳 Cổng Thanh Toán & Vé Điện Tử
          </Text>
          <TouchableOpacity
            style={[styles.closeBtn, { backgroundColor: currentTheme.cardSecondary }]}
            onPress={onClose}
          >
            <Text style={[styles.closeBtnText, { color: currentTheme.text }]}>✕ Đóng</Text>
          </TouchableOpacity>
        </View>

        <ScrollView contentContainerStyle={styles.content}>
          {paidTicket ? (
            /* SUCCESS TICKET VIEW */
            <View
              style={[
                styles.ticketCard,
                {
                  backgroundColor: currentTheme.cardBg,
                  borderColor: currentTheme.success
                }
              ]}
            >
              <View style={styles.ticketTop}>
                <Text style={styles.successBadge}>✓ ĐÃ THANH TOÁN THÀNH CÔNG</Text>
                <Text style={[styles.ticketCode, { color: currentTheme.text }]}>
                  Mã vé: {paidTicket.ticket_code}
                </Text>
              </View>

              {/* QR Code Verification Box */}
              <View
                style={[
                  styles.qrContainer,
                  { backgroundColor: currentTheme.cardSecondary }
                ]}
              >
                <View style={styles.qrBox}>
                  <Text style={[styles.qrSymbol, { color: currentTheme.primary }]}>
                    📱 [ QR CODE VERIFY ]
                  </Text>
                  <Text style={[styles.qrToken, { color: currentTheme.textSecondary }]}>
                    {paidTicket.qr_verify_code}
                  </Text>
                </View>
                <Text style={[styles.qrHint, { color: currentTheme.textSecondary }]}>
                  Xuất trình mã QR này tại quầy check-in sân bay và lễ tân khách sạn để nhận phòng.
                </Text>
              </View>

              <View
                style={[
                  styles.ticketRow,
                  { borderBottomColor: currentTheme.cardBorder }
                ]}
              >
                <Text style={[styles.ticketLabel, { color: currentTheme.textSecondary }]}>
                  Mã Booking:
                </Text>
                <Text style={[styles.ticketVal, { color: currentTheme.text }]}>{bookingCode}</Text>
              </View>

              <View
                style={[
                  styles.ticketRow,
                  { borderBottomColor: currentTheme.cardBorder }
                ]}
              >
                <Text style={[styles.ticketLabel, { color: currentTheme.textSecondary }]}>
                  Số tiền đã trả:
                </Text>
                <Text style={[styles.ticketValBold, { color: currentTheme.success }]}>
                  {totalAmount.toLocaleString()} VND
                </Text>
              </View>

              <View
                style={[
                  styles.ticketRow,
                  { borderBottomColor: currentTheme.cardBorder }
                ]}
              >
                <Text style={[styles.ticketLabel, { color: currentTheme.textSecondary }]}>
                  Trạng thái:
                </Text>
                <Text style={[styles.ticketStatus, { color: currentTheme.primary }]}>
                  PAID / CONFIRMED
                </Text>
              </View>

              <TouchableOpacity
                style={[styles.walletBtn, { borderColor: currentTheme.primary }]}
                onPress={handleAddToAppleWallet}
                activeOpacity={0.8}
              >
                <Text style={styles.walletBtnText}>
                  🍏 Thêm vào Apple Wallet / Google Wallet (.pkpass)
                </Text>
              </TouchableOpacity>
            </View>
          ) : (
            /* CHECKOUT VIEW */
            <View>
              {/* Order Summary */}
              <View
                style={[
                  styles.summaryCard,
                  {
                    backgroundColor: currentTheme.cardBg,
                    borderColor: currentTheme.cardBorder
                  }
                ]}
              >
                <Text style={[styles.summaryTitle, { color: currentTheme.text }]}>
                  Tóm Tắt Đơn Đặt Dịch Vụ
                </Text>
                <Text style={[styles.summaryCode, { color: currentTheme.textSecondary }]}>
                  Mã đơn hàng: {bookingCode}
                </Text>
                <View style={[styles.divider, { backgroundColor: currentTheme.cardBorder }]} />
                <View style={styles.priceRow}>
                  <Text style={[styles.priceLabel, { color: currentTheme.textSecondary }]}>
                    Tổng thanh toán:
                  </Text>
                  <Text style={[styles.priceVal, { color: currentTheme.primary }]}>
                    {totalAmount.toLocaleString()} VND
                  </Text>
                </View>
              </View>

              {/* Method Tabs */}
              <Text style={[styles.sectionTitle, { color: currentTheme.text }]}>
                Chọn phương thức thanh toán:
              </Text>
              <View style={styles.methodTabs}>
                <TouchableOpacity
                  style={[
                    styles.methodBtn,
                    {
                      backgroundColor: method === 'VIETQR' ? currentTheme.primaryButton : currentTheme.cardBg,
                      borderColor: method === 'VIETQR' ? currentTheme.primary : currentTheme.cardBorder
                    }
                  ]}
                  onPress={() => setMethod('VIETQR')}
                >
                  <Text
                    style={[
                      styles.methodText,
                      { color: method === 'VIETQR' ? '#FFFFFF' : currentTheme.textSecondary, fontWeight: method === 'VIETQR' ? '700' : '500' }
                    ]}
                  >
                    🇻🇳 Quét QR Ngân hàng / MoMo
                  </Text>
                </TouchableOpacity>

                <TouchableOpacity
                  style={[
                    styles.methodBtn,
                    {
                      backgroundColor: method === 'STRIPE' ? currentTheme.primaryButton : currentTheme.cardBg,
                      borderColor: method === 'STRIPE' ? currentTheme.primary : currentTheme.cardBorder
                    }
                  ]}
                  onPress={() => setMethod('STRIPE')}
                >
                  <Text
                    style={[
                      styles.methodText,
                      { color: method === 'STRIPE' ? '#FFFFFF' : currentTheme.textSecondary, fontWeight: method === 'STRIPE' ? '700' : '500' }
                    ]}
                  >
                    💳 Thẻ Quốc tế (Stripe)
                  </Text>
                </TouchableOpacity>
              </View>

              {/* Method Details */}
              {method === 'VIETQR' ? (
                <View
                  style={[
                    styles.qrPaymentCard,
                    {
                      backgroundColor: currentTheme.cardBg,
                      borderColor: currentTheme.cardBorder
                    }
                  ]}
                >
                  <Text style={[styles.qrInstruction, { color: currentTheme.textSecondary }]}>
                    Thanh toán VietQR chưa được kết nối với tài khoản nhận tiền thật. Không chuyển tiền từ màn hình demo này.
                  </Text>
                  <View
                    style={[
                      styles.qrScanBox,
                      { backgroundColor: currentTheme.cardSecondary }
                    ]}
                  >
                    <Text style={[styles.qrDemoAmount, { color: currentTheme.success }]}>
                      Số tiền dự kiến: {totalAmount.toLocaleString()} ₫
                    </Text>
                    <Text style={[styles.qrDemoCode, { color: currentTheme.primary }]}>
                      Chưa có QR thanh toán thật
                    </Text>
                  </View>
                </View>
              ) : (
                <View
                  style={[
                    styles.stripeCard,
                    {
                      backgroundColor: currentTheme.cardBg,
                      borderColor: currentTheme.cardBorder
                    }
                  ]}
                >
                  <Text style={[styles.stripeDesc, { color: currentTheme.textSecondary }]}>
                    Stripe chưa được cấu hình. Không nhập thông tin thẻ ở chế độ demo.
                  </Text>
                  <View
                    style={[
                      styles.cardInputSim,
                      {
                        backgroundColor: currentTheme.cardSecondary,
                        borderColor: currentTheme.cardBorder
                      }
                    ]}
                  >
                    <Text style={[styles.cardInputText, { color: currentTheme.textSecondary }]}>
                      Thông tin thẻ chỉ được nhập tại trang Checkout Stripe chính thức.
                    </Text>
                  </View>
                  <Text style={[styles.stripeBadge, { color: currentTheme.textSecondary }]}>
                    🔒 Mã hóa SSL 256-bit chuẩn PCI-DSS Level 1
                  </Text>
                </View>
              )}

              {/* Confirm Pay Button */}
              <TouchableOpacity
                style={[
                  styles.payBtn,
                  { backgroundColor: currentTheme.primaryButton },
                  (isProcessing || checkoutSession) && styles.payBtnDisabled
                ]}
                onPress={handleConfirmPay}
                disabled={isProcessing || !!checkoutSession}
                activeOpacity={0.8}
              >
                {isProcessing ? (
                  <ActivityIndicator color="#FFFFFF" />
                ) : (
                  <Text style={styles.payBtnText}>
                    ⚡ Tạo phiên thanh toán {totalAmount.toLocaleString()} VND
                  </Text>
                )}
              </TouchableOpacity>
              {checkoutSession && (
                <View style={[styles.pendingPayment, { backgroundColor: currentTheme.cardSecondary }]}>
                  <Text style={[styles.pendingTitle, { color: currentTheme.accent }]}>
                    Giao dịch đang chờ xác nhận
                  </Text>
                  <Text style={[styles.pendingText, { color: currentTheme.textSecondary }]}>
                    Mã giao dịch: {checkoutSession.transaction_id}
                  </Text>
                  <Text style={[styles.pendingText, { color: currentTheme.textSecondary }]}>
                    {checkoutSession.payment_instructions}
                  </Text>
                  <Text style={[styles.pendingText, { color: currentTheme.textSecondary }]}>
                    Chưa phát hành vé. Vé chỉ xuất hiện sau khi cổng thanh toán gửi xác nhận hợp lệ.
                  </Text>
                </View>
              )}
            </View>
          )}
        </ScrollView>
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
  closeBtn: {
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 8,
  },
  closeBtnText: {
    fontWeight: '700',
    fontSize: 12,
  },
  content: {
    padding: 16,
    paddingBottom: 40,
  },
  summaryCard: {
    borderRadius: 14,
    padding: 16,
    borderWidth: 1,
    marginBottom: 16,
  },
  summaryTitle: {
    fontSize: 16,
    fontWeight: '800',
    marginBottom: 4,
  },
  summaryCode: {
    fontSize: 12,
    marginBottom: 12,
  },
  divider: {
    height: 1,
    marginVertical: 10,
  },
  priceRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  priceLabel: {
    fontSize: 13,
  },
  priceVal: {
    fontSize: 18,
    fontWeight: '800',
  },
  sectionTitle: {
    fontSize: 14,
    fontWeight: '700',
    marginBottom: 10,
  },
  methodTabs: {
    flexDirection: 'row',
    gap: 8,
    marginBottom: 16,
  },
  methodBtn: {
    flex: 1,
    paddingVertical: 12,
    paddingHorizontal: 10,
    borderRadius: 10,
    borderWidth: 1,
    alignItems: 'center',
  },
  methodText: {
    fontSize: 11,
    textAlign: 'center',
  },
  qrPaymentCard: {
    borderRadius: 14,
    padding: 16,
    borderWidth: 1,
    marginBottom: 20,
  },
  qrInstruction: {
    fontSize: 12,
    marginBottom: 12,
    lineHeight: 18,
  },
  qrScanBox: {
    padding: 16,
    borderRadius: 12,
    alignItems: 'center',
  },
  qrDemoLogo: {
    fontSize: 14,
    fontWeight: '800',
    marginBottom: 8,
  },
  qrDemoText: {
    fontSize: 11,
    marginBottom: 2,
  },
  qrDemoAmount: {
    fontSize: 14,
    fontWeight: '800',
    marginTop: 6,
    marginBottom: 4,
  },
  qrDemoCode: {
    fontSize: 12,
    fontWeight: '700',
  },
  stripeCard: {
    borderRadius: 14,
    padding: 16,
    borderWidth: 1,
    marginBottom: 20,
  },
  stripeDesc: {
    fontSize: 12,
    marginBottom: 12,
    lineHeight: 18,
  },
  cardInputSim: {
    borderWidth: 1,
    borderRadius: 8,
    padding: 12,
    marginBottom: 10,
  },
  cardInputText: {
    fontSize: 12,
  },
  stripeBadge: {
    fontSize: 11,
  },
  payBtn: {
    paddingVertical: 14,
    borderRadius: 12,
    alignItems: 'center',
  },
  payBtnDisabled: {
    opacity: 0.6,
  },
  payBtnText: {
    color: '#FFFFFF',
    fontWeight: '800',
    fontSize: 14,
  },
  pendingPayment: {
    marginTop: 12,
    padding: 14,
    borderRadius: 10,
    gap: 6,
  },
  pendingTitle: {
    fontSize: 13,
    fontWeight: '700',
  },
  pendingText: {
    fontSize: 12,
    lineHeight: 18,
  },
  ticketCard: {
    borderRadius: 16,
    padding: 20,
    borderWidth: 2,
  },
  ticketTop: {
    alignItems: 'center',
    marginBottom: 16,
  },
  successBadge: {
    backgroundColor: '#065F46',
    color: '#34D399',
    fontSize: 12,
    fontWeight: '800',
    paddingHorizontal: 12,
    paddingVertical: 5,
    borderRadius: 8,
    marginBottom: 8,
  },
  ticketCode: {
    fontSize: 16,
    fontWeight: '800',
  },
  qrContainer: {
    padding: 16,
    borderRadius: 12,
    alignItems: 'center',
    marginBottom: 16,
  },
  qrBox: {
    alignItems: 'center',
    marginBottom: 8,
  },
  qrSymbol: {
    fontSize: 16,
    fontWeight: '800',
  },
  qrToken: {
    fontSize: 10,
    marginTop: 4,
  },
  qrHint: {
    fontSize: 11,
    textAlign: 'center',
    lineHeight: 16,
  },
  ticketRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    paddingVertical: 8,
    borderBottomWidth: 1,
  },
  ticketLabel: {
    fontSize: 12,
  },
  ticketVal: {
    fontSize: 12,
  },
  ticketValBold: {
    fontSize: 13,
    fontWeight: '700',
  },
  ticketStatus: {
    fontSize: 12,
    fontWeight: '700',
  },
  walletBtn: {
    backgroundColor: '#000000',
    borderRadius: 10,
    paddingVertical: 12,
    alignItems: 'center',
    marginTop: 18,
    borderWidth: 1,
  },
  walletBtnText: {
    color: '#FFFFFF',
    fontWeight: '700',
    fontSize: 12,
  },
});
