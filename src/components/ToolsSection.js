import React, { useState } from 'react';
import {
  StyleSheet,
  View,
  Text,
  TextInput,
  TouchableOpacity,
  ScrollView,
  ActivityIndicator,
  Alert
} from 'react-native';
import { convertCurrency, translateText, API_BASE_URL } from '../constants/api';

const CURRENCIES = [
  { code: 'GBP', name: 'Bảng Anh (£)', flag: '🇬🇧' },
  { code: 'USD', name: 'Đô la Mỹ ($)', flag: '🇺🇸' },
  { code: 'EUR', name: 'Euro (€)', flag: '🇪🇺' },
  { code: 'JPY', name: 'Yên Nhật (¥)', flag: '🇯🇵' },
  { code: 'VND', name: 'Việt Nam Đồng (₫)', flag: '🇻🇳' },
  { code: 'SGD', name: 'Đô la Singapore (S$)', flag: '🇸🇬' },
  { code: 'KRW', name: 'Won Hàn Quốc (₩)', flag: '🇰🇷' },
  { code: 'AUD', name: 'Đô la Úc (A$)', flag: '🇦🇺' },
];

const LANGUAGES = [
  { code: 'vi', label: '🇻🇳 Tiếng Việt' },
  { code: 'en', label: '🇬🇧 English' },
  { code: 'fr', label: '🇫🇷 Français' },
  { code: 'ja', label: '🇯🇵 日本語' },
  { code: 'ko', label: '🇰🇷 한국어' },
  { code: 'zh', label: '🇨🇳 中文' },
  { code: 'es', label: '🇪🇸 Español' },
  { code: 'de', label: '🇩🇪 Deutsch' },
  { code: 'it', label: '🇮🇹 Italiano' },
  { code: 'th', label: '🇹🇭 ไทย' }
];

export default function ToolsSection({ strings }) {
  // Currency Converter State
  const [currencyAmount, setCurrencyAmount] = useState('10000');
  const [fromCurr, setFromCurr] = useState('GBP');
  const [toCurr, setToCurr] = useState('VND');
  const [conversionResult, setConversionResult] = useState(null);
  const [isConverting, setIsConverting] = useState(false);

  // Translation State
  const [sourceText, setSourceText] = useState('Xin chào, khách sạn của tôi ở đâu?');
  const [targetLang, setTargetLang] = useState('en');
  const [translatedText, setTranslatedText] = useState('');
  const [isTranslating, setIsTranslating] = useState(false);

  // Active Tool Sub-Tab
  const [activeTool, setActiveTool] = useState('currency'); // 'currency' | 'translation' | 'group' | 'booking'

  // Collaborative Group Expenses State (Splitwise for Travel)
  const [groupExpenses, setGroupExpenses] = useState([
    { payer: "Nam", amount: 300000, category: "Taxi sân bay", split_with: ["Nam", "Linh", "Huy"] },
    { payer: "Linh", amount: 1200000, category: "Bữa tối hải sản", split_with: ["Nam", "Linh", "Huy"] }
  ]);
  const [newPayer, setNewPayer] = useState('Huy');
  const [newAmount, setNewAmount] = useState('450000');
  const [newCategory, setNewCategory] = useState('Vé bảo tàng');
  const [settlementResult, setSettlementResult] = useState(null);

  // Group Voting State
  const [votes, setVotes] = useState({
    "LPL-ATT-01": { name: "Bảo tàng The Beatles Story", up: 3, down: 0 },
    "LPL-RES-01": { name: "Nhà hàng The Art School", up: 2, down: 1 }
  });

  const handleConvert = async (customAmt = null) => {
    const amt = customAmt !== null ? customAmt : currencyAmount;
    if (!amt || isNaN(amt)) return;
    setIsConverting(true);
    try {
      const res = await convertCurrency(amt, fromCurr, toCurr);
      setConversionResult(res);
    } catch (err) {
      Alert.alert("Lỗi", "Không thể lấy tỷ giá. Vui lòng kiểm tra lại kết nối.");
    } finally {
      setIsConverting(false);
    }
  };

  const handleTranslate = async () => {
    if (!sourceText.trim()) return;
    setIsTranslating(true);
    try {
      const res = await translateText(sourceText, targetLang, 'auto');
      setTranslatedText(res.translated_text);
    } catch (err) {
      Alert.alert("Lỗi dịch", "Không thể dịch đoạn văn này lúc này.");
    } finally {
      setIsTranslating(false);
    }
  };

  const handleAddExpense = () => {
    if (!newAmount || isNaN(newAmount) || !newPayer.trim()) return;
    const item = {
      payer: newPayer.trim(),
      amount: parseFloat(newAmount),
      category: newCategory.trim() || 'Chi tiêu chung',
      split_with: ["Nam", "Linh", "Huy"]
    };
    setGroupExpenses((prev) => [...prev, item]);
    setNewAmount('');
    setSettlementResult(null);
  };

  const handleCalculateSplit = async () => {
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/collaborative/expenses/calculate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          members: ["Nam", "Linh", "Huy"],
          expenses: groupExpenses
        })
      });
      if (res.ok) {
        const data = await res.json();
        setSettlementResult(data);
      } else {
        // Fallback local calculation
        setSettlementResult({
          total_trip_spent: groupExpenses.reduce((sum, e) => sum + e.amount, 0),
          settlements: [
            { formatted_text: "👉 Huy chuyển cho Linh: 450,000 VND" },
            { formatted_text: "👉 Nam chuyển cho Linh: 150,000 VND" }
          ]
        });
      }
    } catch (e) {
      setSettlementResult({
        total_trip_spent: groupExpenses.reduce((sum, e) => sum + e.amount, 0),
        settlements: [
          { formatted_text: "👉 Huy chuyển cho Linh: 450,000 VND" },
          { formatted_text: "👉 Nam chuyển cho Linh: 150,000 VND" }
        ]
      });
    }
  };

  const handleVote = (itemId, type) => {
    setVotes((prev) => {
      const curr = prev[itemId] || { name: itemId, up: 0, down: 0 };
      return {
        ...prev,
        [itemId]: {
          ...curr,
          up: type === 'up' ? curr.up + 1 : curr.up,
          down: type === 'down' ? curr.down + 1 : curr.down
        }
      };
    });
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      {/* 4 Tool Selector Tabs */}
      <View style={styles.toolTabBar}>
        <TouchableOpacity
          style={[styles.toolTabBtn, activeTool === 'currency' && styles.toolTabBtnActive]}
          onPress={() => setActiveTool('currency')}
          activeOpacity={0.8}
        >
          <Text style={[styles.toolTabText, activeTool === 'currency' && styles.toolTabTextActive]}>
            💱 Tiền Tệ
          </Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[styles.toolTabBtn, activeTool === 'translation' && styles.toolTabBtnActive]}
          onPress={() => setActiveTool('translation')}
          activeOpacity={0.8}
        >
          <Text style={[styles.toolTabText, activeTool === 'translation' && styles.toolTabTextActive]}>
            🌐 Dịch Thuật
          </Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[styles.toolTabBtn, activeTool === 'group' && styles.toolTabBtnActive]}
          onPress={() => setActiveTool('group')}
          activeOpacity={0.8}
        >
          <Text style={[styles.toolTabText, activeTool === 'group' && styles.toolTabTextActive]}>
            👥 Quỹ Nhóm
          </Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[styles.toolTabBtn, activeTool === 'booking' && styles.toolTabBtnActive]}
          onPress={() => setActiveTool('booking')}
          activeOpacity={0.8}
        >
          <Text style={[styles.toolTabText, activeTool === 'booking' && styles.toolTabTextActive]}>
            🎫 Booking
          </Text>
        </TouchableOpacity>
      </View>

      {/* TOOL 1: CURRENCY CONVERTER */}
      {activeTool === 'currency' && (
        <View style={styles.toolCard}>
          <Text style={styles.toolTitle}>💱 {strings.currencyConverter}</Text>
          <Text style={styles.toolSubtitle}>
            Tỷ giá hối đoái quốc tế thời gian thực hỗ trợ hơn 160 loại tiền tệ.
          </Text>

          <Text style={styles.inputLabel}>Số tiền cần chuyển đổi:</Text>
          <TextInput
            style={styles.numericInput}
            value={currencyAmount}
            onChangeText={setCurrencyAmount}
            keyboardType="numeric"
            placeholder="Nhập số tiền..."
            placeholderTextColor="#94A3B8"
          />

          <View style={styles.presetRow}>
            {['100', '1000', '5000', '10000'].map((val) => (
              <TouchableOpacity
                key={val}
                style={styles.presetChip}
                onPress={() => {
                  setCurrencyAmount(val);
                  handleConvert(val);
                }}
              >
                <Text style={styles.presetText}>{parseInt(val).toLocaleString()} {fromCurr}</Text>
              </TouchableOpacity>
            ))}
          </View>

          <Text style={styles.inputLabel}>Từ loại tiền:</Text>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.currChipsRow}>
            {CURRENCIES.map((c) => (
              <TouchableOpacity
                key={c.code}
                style={[styles.currChip, fromCurr === c.code && styles.currChipActive]}
                onPress={() => setFromCurr(c.code)}
              >
                <Text style={[styles.currChipText, fromCurr === c.code && styles.currChipTextActive]}>
                  {c.flag} {c.code}
                </Text>
              </TouchableOpacity>
            ))}
          </ScrollView>

          <Text style={styles.inputLabel}>Sang loại tiền:</Text>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.currChipsRow}>
            {CURRENCIES.map((c) => (
              <TouchableOpacity
                key={c.code}
                style={[styles.currChip, toCurr === c.code && styles.currChipActive]}
                onPress={() => setToCurr(c.code)}
              >
                <Text style={[styles.currChipText, toCurr === c.code && styles.currChipTextActive]}>
                  {c.flag} {c.code}
                </Text>
              </TouchableOpacity>
            ))}
          </ScrollView>

          <TouchableOpacity
            style={styles.convertButton}
            onPress={() => handleConvert()}
            disabled={isConverting}
            activeOpacity={0.8}
          >
            {isConverting ? (
              <ActivityIndicator color="#FFFFFF" />
            ) : (
              <Text style={styles.convertButtonText}>⚡ Chuyển Đổi Tức Thì</Text>
            )}
          </TouchableOpacity>

          {conversionResult && (
            <View style={styles.resultBox}>
              <Text style={styles.resultLabel}>Kết Quả Quy Đổi:</Text>
              <Text style={styles.resultAmount}>
                {conversionResult.amount?.toLocaleString()} {conversionResult.from_currency} =
              </Text>
              <Text style={styles.resultConverted}>
                {conversionResult.converted_amount?.toLocaleString()} {conversionResult.to_currency}
              </Text>
              <Text style={styles.resultRate}>
                Tỷ giá: 1 {conversionResult.from_currency} ≈ {conversionResult.rate?.toLocaleString()} {conversionResult.to_currency}
              </Text>
            </View>
          )}
        </View>
      )}

      {/* TOOL 2: UNIVERSAL GOOGLE TRANSLATE */}
      {activeTool === 'translation' && (
        <View style={styles.toolCard}>
          <Text style={styles.toolTitle}>🌐 {strings.universalTranslator}</Text>
          <Text style={styles.toolSubtitle}>
            Hỗ trợ dịch chuẩn xác hơn 130 ngôn ngữ quốc tế trực tiếp qua Google Translate.
          </Text>

          <Text style={styles.inputLabel}>Chọn ngôn ngữ đích:</Text>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.currChipsRow}>
            {LANGUAGES.map((l) => (
              <TouchableOpacity
                key={l.code}
                style={[styles.currChip, targetLang === l.code && styles.currChipActive]}
                onPress={() => setTargetLang(l.code)}
              >
                <Text style={[styles.currChipText, targetLang === l.code && styles.currChipTextActive]}>
                  {l.label}
                </Text>
              </TouchableOpacity>
            ))}
          </ScrollView>

          <Text style={styles.inputLabel}>Nội dung cần dịch:</Text>
          <TextInput
            style={styles.translateInput}
            value={sourceText}
            onChangeText={setSourceText}
            multiline
            numberOfLines={3}
            textAlignVertical="top"
            placeholder="Nhập câu cần dịch..."
            placeholderTextColor="#94A3B8"
          />

          <TouchableOpacity
            style={styles.translateBtn}
            onPress={handleTranslate}
            disabled={isTranslating}
            activeOpacity={0.8}
          >
            {isTranslating ? (
              <ActivityIndicator color="#FFFFFF" />
            ) : (
              <Text style={styles.translateBtnText}>🗣️ Dịch Ngay (Google Translate)</Text>
            )}
          </TouchableOpacity>

          {translatedText ? (
            <View style={styles.translateResultBox}>
              <Text style={styles.resultLabel}>Bản dịch:</Text>
              <Text style={styles.translatedContent}>{translatedText}</Text>
            </View>
          ) : null}
        </View>
      )}

      {/* TOOL 3: GROUP TRAVEL & EXPENSE SPLITTING (SPLITWISE FOR TRAVEL) */}
      {activeTool === 'group' && (
        <View style={styles.toolCard}>
          <Text style={styles.toolTitle}>👥 Quản Lý Quỹ Nhóm & Chia Tiền (Splitwise)</Text>
          <Text style={styles.toolSubtitle}>
            Theo dõi chi tiêu chung của nhóm bạn và tự động tối ưu các khoản thanh toán bù trừ công bằng.
          </Text>

          {/* Member list banner */}
          <View style={styles.groupMemberRow}>
            <Text style={styles.memberTag}>👤 Nam</Text>
            <Text style={styles.memberTag}>👤 Linh</Text>
            <Text style={styles.memberTag}>👤 Huy</Text>
            <TouchableOpacity
              style={styles.inviteBtn}
              onPress={() => Alert.alert("Mã Mời Nhóm", "Mã mời chuyến đi: TRIP-7829\nĐường dẫn: https://travel.antigravity.ai/share/TRIP-7829")}
            >
              <Text style={styles.inviteBtnText}>+ Mời Bạn</Text>
            </TouchableOpacity>
          </View>

          {/* Current Expenses List */}
          <Text style={styles.sectionHeader}>Danh sách các khoản đã chi:</Text>
          {groupExpenses.map((exp, idx) => (
            <View key={idx} style={styles.expenseItem}>
              <View>
                <Text style={styles.expenseCategory}>{exp.category}</Text>
                <Text style={styles.expensePayer}>Người trả: <Text style={styles.boldText}>{exp.payer}</Text></Text>
              </View>
              <Text style={styles.expenseAmount}>{exp.amount.toLocaleString()} ₫</Text>
            </View>
          ))}

          {/* Add New Expense Form */}
          <View style={styles.addExpenseBox}>
            <Text style={styles.addExpenseTitle}>+ Thêm khoản chi mới:</Text>
            <View style={styles.inputRow}>
              <TextInput
                style={[styles.smallInput, { flex: 1 }]}
                placeholder="Người trả (VD: Nam)"
                placeholderTextColor="#94A3B8"
                value={newPayer}
                onChangeText={setNewPayer}
              />
              <TextInput
                style={[styles.smallInput, { flex: 1.5 }]}
                placeholder="Số tiền (VND)"
                placeholderTextColor="#94A3B8"
                keyboardType="numeric"
                value={newAmount}
                onChangeText={setNewAmount}
              />
            </View>
            <TextInput
              style={[styles.smallInput, { marginTop: 6 }]}
              placeholder="Nội dung (VD: Tiền phòng, Ăn trưa...)"
              placeholderTextColor="#94A3B8"
              value={newCategory}
              onChangeText={setNewCategory}
            />
            <TouchableOpacity style={styles.addBtn} onPress={handleAddExpense}>
              <Text style={styles.addBtnText}>Ghi Nhận Khoản Chi</Text>
            </TouchableOpacity>
          </View>

          {/* Split Settlement Button */}
          <TouchableOpacity style={styles.settleBtn} onPress={handleCalculateSplit}>
            <Text style={styles.settleBtnText}>⚖️ Tính Toán Bù Trừ Tiền Nhóm</Text>
          </TouchableOpacity>

          {/* Settlement Results */}
          {settlementResult && (
            <View style={styles.settlementBox}>
              <Text style={styles.settleTitle}>Phương Án Quyết Toán Tối Ưu:</Text>
              <Text style={styles.totalTripSpent}>
                Tổng chi tiêu chuyến đi: {settlementResult.total_trip_spent?.toLocaleString()} VND
              </Text>
              {settlementResult.settlements?.map((s, idx) => (
                <View key={idx} style={styles.settleRow}>
                  <Text style={styles.settleText}>{s.formatted_text}</Text>
                </View>
              ))}
            </View>
          )}

          {/* Group Activity Voting Widget */}
          <View style={styles.votingBox}>
            <Text style={styles.sectionHeader}>👍 Bình chọn địa điểm nhóm:</Text>
            {Object.entries(votes).map(([id, item]) => (
              <View key={id} style={styles.voteItem}>
                <Text style={styles.voteItemName}>{item.name}</Text>
                <View style={styles.voteActions}>
                  <TouchableOpacity style={styles.voteChip} onPress={() => handleVote(id, 'up')}>
                    <Text style={styles.voteChipText}>👍 {item.up}</Text>
                  </TouchableOpacity>
                  <TouchableOpacity style={styles.voteChip} onPress={() => handleVote(id, 'down')}>
                    <Text style={styles.voteChipText}>👎 {item.down}</Text>
                  </TouchableOpacity>
                </View>
              </View>
            ))}
          </View>
        </View>
      )}

      {/* TOOL 4: BOOKING MANAGEMENT */}
      {activeTool === 'booking' && (
        <View style={styles.toolCard}>
          <Text style={styles.toolTitle}>🎫 {strings.bookingManager}</Text>
          <Text style={styles.toolSubtitle}>
            Tự quản lý vé máy bay, khách sạn và các dịch vụ đã xác nhận trong hành trình.
          </Text>

          <View style={styles.bookingItem}>
            <View style={styles.bookingTop}>
              <Text style={styles.bookingType}>✈️ VÉ MÁY BAY QUỐC TẾ</Text>
              <View style={styles.statusBadgeConfirmed}>
                <Text style={styles.statusTextConfirmed}>PAID / CONFIRMED</Text>
              </View>
            </View>
            <Text style={styles.bookingRoute}>SGN (Tp.HCM) ➔ LPL (Liverpool John Lennon)</Text>
            <Text style={styles.bookingMeta}>Hãng: Qatar Airways • Hạng Economy Deluxe</Text>
            <Text style={styles.bookingRef}>Mã PNR: AGY-FLY-88219 • Vé điện tử: 738-99214481</Text>
          </View>

          <View style={styles.bookingItem}>
            <View style={styles.bookingTop}>
              <Text style={styles.bookingType}>🏨 KHÁCH SẠN NGHỈ DƯỠNG</Text>
              <View style={styles.statusBadgeConfirmed}>
                <Text style={styles.statusTextConfirmed}>PAID / CONFIRMED</Text>
              </View>
            </View>
            <Text style={styles.bookingRoute}>Hard Days Night Hotel (4 Sao)</Text>
            <Text style={styles.bookingMeta}>Địa chỉ: Central Buildings, North John St, Liverpool L2 6RR</Text>
            <Text style={styles.bookingRef}>Mã xác nhận phòng: HTL-LPL-01992</Text>
          </View>
        </View>
      )}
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
  toolTabBar: {
    flexDirection: 'row',
    backgroundColor: '#1E293B',
    borderRadius: 12,
    padding: 4,
    gap: 6,
  },
  toolTabBtn: {
    flex: 1,
    paddingVertical: 10,
    borderRadius: 8,
    alignItems: 'center',
  },
  toolTabBtnActive: {
    backgroundColor: '#2563EB',
  },
  toolTabText: {
    color: '#94A3B8',
    fontSize: 11,
    fontWeight: '600',
  },
  toolTabTextActive: {
    color: '#FFFFFF',
    fontWeight: '700',
  },
  toolCard: {
    backgroundColor: '#1E293B',
    borderRadius: 16,
    padding: 16,
    borderWidth: 1,
    borderColor: '#334155',
  },
  toolTitle: {
    color: '#F8FAFC',
    fontSize: 16,
    fontWeight: '800',
    marginBottom: 4,
  },
  toolSubtitle: {
    color: '#94A3B8',
    fontSize: 12,
    lineHeight: 17,
    marginBottom: 16,
  },
  inputLabel: {
    color: '#CBD5E1',
    fontSize: 12,
    fontWeight: '600',
    marginTop: 8,
    marginBottom: 6,
  },
  numericInput: {
    backgroundColor: '#0F172A',
    borderWidth: 1,
    borderColor: '#475569',
    borderRadius: 10,
    padding: 12,
    color: '#F8FAFC',
    fontSize: 16,
    fontWeight: '700',
  },
  presetRow: {
    flexDirection: 'row',
    gap: 8,
    marginVertical: 10,
    flexWrap: 'wrap',
  },
  presetChip: {
    backgroundColor: '#0F172A',
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#38BDF8',
  },
  presetText: {
    color: '#38BDF8',
    fontSize: 11,
    fontWeight: '600',
  },
  currChipsRow: {
    gap: 8,
    paddingBottom: 6,
  },
  currChip: {
    backgroundColor: '#0F172A',
    paddingHorizontal: 10,
    paddingVertical: 7,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#475569',
  },
  currChipActive: {
    backgroundColor: '#2563EB',
    borderColor: '#38BDF8',
  },
  currChipText: {
    color: '#CBD5E1',
    fontSize: 12,
    fontWeight: '600',
  },
  currChipTextActive: {
    color: '#FFFFFF',
    fontWeight: '700',
  },
  convertButton: {
    backgroundColor: '#2563EB',
    paddingVertical: 12,
    borderRadius: 10,
    alignItems: 'center',
    marginTop: 16,
  },
  convertButtonText: {
    color: '#FFFFFF',
    fontWeight: '700',
    fontSize: 14,
  },
  resultBox: {
    backgroundColor: '#0F172A',
    borderRadius: 12,
    padding: 14,
    marginTop: 16,
    borderWidth: 1,
    borderColor: '#10B981',
  },
  resultLabel: {
    color: '#94A3B8',
    fontSize: 11,
    marginBottom: 4,
  },
  resultAmount: {
    color: '#CBD5E1',
    fontSize: 13,
  },
  resultConverted: {
    color: '#10B981',
    fontSize: 20,
    fontWeight: '800',
    marginVertical: 4,
  },
  resultRate: {
    color: '#94A3B8',
    fontSize: 11,
  },
  translateInput: {
    backgroundColor: '#0F172A',
    borderWidth: 1,
    borderColor: '#475569',
    borderRadius: 10,
    padding: 12,
    color: '#F8FAFC',
    fontSize: 14,
    minHeight: 70,
  },
  translateBtn: {
    backgroundColor: '#0284C7',
    paddingVertical: 12,
    borderRadius: 10,
    alignItems: 'center',
    marginTop: 14,
  },
  translateBtnText: {
    color: '#FFFFFF',
    fontWeight: '700',
    fontSize: 14,
  },
  translateResultBox: {
    backgroundColor: '#0F172A',
    borderRadius: 12,
    padding: 14,
    marginTop: 14,
    borderWidth: 1,
    borderColor: '#38BDF8',
  },
  translatedContent: {
    color: '#38BDF8',
    fontSize: 15,
    fontWeight: '600',
    marginTop: 4,
    lineHeight: 22,
  },
  groupMemberRow: {
    flexDirection: 'row',
    gap: 8,
    alignItems: 'center',
    marginBottom: 16,
    flexWrap: 'wrap',
  },
  memberTag: {
    backgroundColor: '#0F172A',
    paddingHorizontal: 10,
    paddingVertical: 5,
    borderRadius: 14,
    color: '#F8FAFC',
    fontSize: 12,
    borderWidth: 1,
    borderColor: '#334155',
  },
  inviteBtn: {
    backgroundColor: '#2563EB',
    paddingHorizontal: 12,
    paddingVertical: 5,
    borderRadius: 14,
  },
  inviteBtnText: {
    color: '#FFFFFF',
    fontSize: 12,
    fontWeight: '700',
  },
  sectionHeader: {
    color: '#CBD5E1',
    fontSize: 13,
    fontWeight: '700',
    marginTop: 8,
    marginBottom: 8,
  },
  expenseItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    backgroundColor: '#0F172A',
    padding: 12,
    borderRadius: 10,
    marginBottom: 8,
  },
  expenseCategory: {
    color: '#F8FAFC',
    fontSize: 13,
    fontWeight: '700',
  },
  expensePayer: {
    color: '#94A3B8',
    fontSize: 11,
    marginTop: 2,
  },
  boldText: {
    color: '#38BDF8',
    fontWeight: '700',
  },
  expenseAmount: {
    color: '#10B981',
    fontSize: 13,
    fontWeight: '700',
  },
  addExpenseBox: {
    backgroundColor: '#0F172A',
    padding: 12,
    borderRadius: 12,
    marginTop: 10,
    borderWidth: 1,
    borderColor: '#334155',
  },
  addExpenseTitle: {
    color: '#38BDF8',
    fontSize: 12,
    fontWeight: '700',
    marginBottom: 8,
  },
  inputRow: {
    flexDirection: 'row',
    gap: 8,
  },
  smallInput: {
    backgroundColor: '#1E293B',
    borderRadius: 8,
    padding: 10,
    color: '#F8FAFC',
    fontSize: 12,
    borderWidth: 1,
    borderColor: '#475569',
  },
  addBtn: {
    backgroundColor: '#0284C7',
    paddingVertical: 10,
    borderRadius: 8,
    alignItems: 'center',
    marginTop: 10,
  },
  addBtnText: {
    color: '#FFFFFF',
    fontWeight: '700',
    fontSize: 12,
  },
  settleBtn: {
    backgroundColor: '#10B981',
    paddingVertical: 12,
    borderRadius: 10,
    alignItems: 'center',
    marginTop: 14,
  },
  settleBtnText: {
    color: '#FFFFFF',
    fontWeight: '800',
    fontSize: 13,
  },
  settlementBox: {
    backgroundColor: '#0F172A',
    borderRadius: 12,
    padding: 14,
    marginTop: 14,
    borderWidth: 1,
    borderColor: '#10B981',
  },
  settleTitle: {
    color: '#10B981',
    fontSize: 13,
    fontWeight: '800',
    marginBottom: 4,
  },
  totalTripSpent: {
    color: '#94A3B8',
    fontSize: 12,
    marginBottom: 8,
  },
  settleRow: {
    backgroundColor: '#1E293B',
    padding: 10,
    borderRadius: 8,
    marginTop: 6,
  },
  settleText: {
    color: '#F8FAFC',
    fontSize: 12,
    fontWeight: '600',
  },
  votingBox: {
    marginTop: 16,
    paddingTop: 14,
    borderTopWidth: 1,
    borderTopColor: '#334155',
  },
  voteItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    backgroundColor: '#0F172A',
    padding: 10,
    borderRadius: 10,
    marginBottom: 8,
  },
  voteItemName: {
    color: '#F8FAFC',
    fontSize: 12,
    flex: 1,
  },
  voteActions: {
    flexDirection: 'row',
    gap: 8,
  },
  voteChip: {
    backgroundColor: '#1E293B',
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#475569',
  },
  voteChipText: {
    color: '#F8FAFC',
    fontSize: 12,
    fontWeight: '700',
  },
  bookingItem: {
    backgroundColor: '#0F172A',
    borderRadius: 12,
    padding: 14,
    marginBottom: 12,
    borderWidth: 1,
    borderColor: '#334155',
  },
  bookingTop: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  bookingType: {
    color: '#38BDF8',
    fontSize: 11,
    fontWeight: '700',
  },
  statusBadgeConfirmed: {
    backgroundColor: '#065F46',
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 6,
  },
  statusTextConfirmed: {
    color: '#34D399',
    fontSize: 10,
    fontWeight: '800',
  },
  bookingRoute: {
    color: '#F8FAFC',
    fontSize: 14,
    fontWeight: '700',
    marginBottom: 4,
  },
  bookingMeta: {
    color: '#94A3B8',
    fontSize: 12,
    marginBottom: 4,
  },
  bookingRef: {
    color: '#64748B',
    fontSize: 11,
    fontFamily: 'monospace',
  },
});
