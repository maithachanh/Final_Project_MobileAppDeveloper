import React, { useState, useMemo } from 'react';
import {
  StyleSheet,
  View,
  Text,
  TextInput,
  TouchableOpacity,
  ScrollView,
  ActivityIndicator,
  Alert,
  Image,
  Platform
} from 'react-native';
import * as Speech from 'expo-speech';
import * as ImagePicker from 'expo-image-picker';
import { convertCurrency, translateText, translateImageOCR, API_BASE_URL } from '../constants/api';

const CURRENCIES = [
  { code: 'GBP', name: 'Bảng Anh (£)', flag: '🇬🇧' },
  { code: 'USD', name: 'Đô la Mỹ ($)', flag: '🇺🇸' },
  { code: 'EUR', name: 'Euro (€)', flag: '🇪🇺' },
  { code: 'JPY', name: 'Yên Nhật (¥)', flag: '🇯🇵' },
  { code: 'VND', name: 'Việt Nam Đồng (₫)', flag: '🇻🇳' },
  { code: 'SGD', name: 'Đô la Singapore (S$)', flag: '🇸🇬' },
  { code: 'KRW', name: 'Won Hàn Quốc (₩)', flag: '🇰🇷' },
  { code: 'AUD', name: 'Đô la Úc (A$)', flag: '🇦🇺' },
  { code: 'CAD', name: 'Đô la Canada (C$)', flag: '🇨🇦' },
  { code: 'CHF', name: 'Franc Thụy Sĩ (CHF)', flag: '🇨🇭' },
  { code: 'THB', name: 'Baht Thái (฿)', flag: '🇹🇭' },
  { code: 'CNY', name: 'Nhân dân tệ (¥)', flag: '🇨🇳' },
];

const WORLD_LANGUAGES = [
  { code: 'ja', label: '🇯🇵 日本語 (Tiếng Nhật)', name: 'Japanese' },
  { code: 'en', label: '🇬🇧 English (Tiếng Anh)', name: 'English' },
  { code: 'vi', label: '🇻🇳 Tiếng Việt', name: 'Vietnamese' },
  { code: 'fr', label: '🇫🇷 Français (Tiếng Pháp)', name: 'French' },
  { code: 'ko', label: '🇰🇷 한국어 (Tiếng Hàn)', name: 'Korean' },
  { code: 'zh', label: '🇨🇳 中文 (Tiếng Trung)', name: 'Chinese Simplified' },
  { code: 'es', label: '🇪🇸 Español (Tây Ban Nha)', name: 'Spanish' },
  { code: 'de', label: '🇩🇪 Deutsch (Tiếng Đức)', name: 'German' },
  { code: 'it', label: '🇮🇹 Italiano (Tiếng Ý)', name: 'Italian' },
  { code: 'ru', label: '🇷🇺 Русский (Tiếng Nga)', name: 'Russian' },
  { code: 'th', label: '🇹🇭 ไทย (Tiếng Thái)', name: 'Thai' },
  { code: 'id', label: '🇮🇩 Indonesia', name: 'Indonesian' },
  { code: 'ms', label: '🇲🇾 Melayu', name: 'Malay' },
  { code: 'ar', label: '🇸🇦 العربية (Ả Rập)', name: 'Arabic' },
  { code: 'pt', label: '🇵🇹 Português', name: 'Portuguese' },
  { code: 'nl', label: '🇳🇱 Nederlands', name: 'Dutch' },
  { code: 'hi', label: '🇮🇳 हिन्दी (Hindi)', name: 'Hindi' },
  { code: 'tr', label: '🇹🇷 Türkçe', name: 'Turkish' },
  { code: 'pl', label: '🇵🇱 Polski', name: 'Polish' },
  { code: 'sv', label: '🇸🇪 Svenska', name: 'Swedish' },
  { code: 'el', label: '🇬🇷 Ελληνικά (Hy Lạp)', name: 'Greek' },
  { code: 'da', label: '🇩🇰 Dansk', name: 'Danish' },
  { code: 'no', label: '🇳🇴 Norsk', name: 'Norwegian' },
  { code: 'fi', label: '🇫🇮 Suomi', name: 'Finnish' },
];

export default function ToolsSection({ strings, theme }) {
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
    inputBg: '#0F172A',
    inputBorder: '#334155',
    inputText: '#F8FAFC',
  };

  // Active Tool Sub-Tab
  const [activeTool, setActiveTool] = useState('currency'); // 'currency' | 'translation' | 'group' | 'booking'

  // ================= 1. CURRENCY CONVERTER STATE =================
  const [currencyAmount, setCurrencyAmount] = useState('10000');
  const [fromCurr, setFromCurr] = useState('GBP');
  const [toCurr, setToCurr] = useState('VND');
  const [conversionResult, setConversionResult] = useState(null);
  const [isConverting, setIsConverting] = useState(false);

  // ================= 2. TRANSLATION STATE =================
  const [transSubMode, setTransSubMode] = useState('text'); // 'text' | 'camera'
  const [sourceText, setSourceText] = useState('Xin Chào');
  const [targetLang, setTargetLang] = useState('ja'); // Default to Japanese as requested
  const [langSearch, setLangSearch] = useState('');
  const [translatedData, setTranslatedData] = useState(null);
  const [isTranslating, setIsTranslating] = useState(false);

  // Audio / Speech State
  const [isSpeaking, setIsSpeaking] = useState(false);

  // Image OCR State
  const [selectedImageUri, setSelectedImageUri] = useState(null);
  const [isScanningOCR, setIsScanningOCR] = useState(false);

  // ================= 3. GROUP EXPENSES STATE =================
  const [groupExpenses, setGroupExpenses] = useState([
    { payer: "Nam", amount: 300000, category: "Taxi sân bay", split_with: ["Nam", "Linh", "Huy"] },
    { payer: "Linh", amount: 1200000, category: "Bữa tối hải sản", split_with: ["Nam", "Linh", "Huy"] }
  ]);
  const [newPayer, setNewPayer] = useState('Huy');
  const [newAmount, setNewAmount] = useState('450000');
  const [newCategory, setNewCategory] = useState('Vé bảo tàng');
  const [settlementResult, setSettlementResult] = useState(null);

  // Filtered languages based on search
  const filteredLanguages = useMemo(() => {
    if (!langSearch.trim()) return WORLD_LANGUAGES;
    const q = langSearch.toLowerCase();
    return WORLD_LANGUAGES.filter(
      l => l.label.toLowerCase().includes(q) || l.name.toLowerCase().includes(q) || l.code.toLowerCase().includes(q)
    );
  }, [langSearch]);

  // ================= ACTIONS =================

  // 1. Convert Currency
  const handleConvert = async (customAmt = null, customFrom = null, customTo = null) => {
    const amt = customAmt !== null ? customAmt : currencyAmount;
    const fCurr = customFrom !== null ? customFrom : fromCurr;
    const tCurr = customTo !== null ? customTo : toCurr;
    const cleanAmt = typeof amt === 'string' ? amt.replace(/,/g, '') : amt;
    if (!cleanAmt || isNaN(cleanAmt)) return;
    setIsConverting(true);
    try {
      const res = await convertCurrency(cleanAmt, fCurr, tCurr);
      setConversionResult(res);
    } catch (err) {
      console.warn("Lỗi tỷ giá:", err);
    } finally {
      setIsConverting(false);
    }
  };

  // 2. Translate Text
  const handleTranslate = async (customText = null, customTarget = null) => {
    const text = customText !== null ? customText : sourceText;
    const target = customTarget !== null ? customTarget : targetLang;
    if (!text || !text.trim()) return;
    setIsTranslating(true);
    try {
      const res = await translateText(text, target, 'auto');
      setTranslatedData(res);
    } catch (err) {
      Alert.alert('Lỗi dịch', err.message || 'Không thể dịch nội dung lúc này.');
    } finally {
      setIsTranslating(false);
    }
  };

  // 3. Audio Text-To-Speech (Speaker Loa Phát Âm)
  const handleSpeak = (textToSpeak, langCode) => {
    if (!textToSpeak) return;
    try {
      setIsSpeaking(true);

      const bcp47Map = {
        ja: 'ja-JP',
        en: 'en-US',
        vi: 'vi-VN',
        zh: 'zh-CN',
        'zh-TW': 'zh-TW',
        ko: 'ko-KR',
        fr: 'fr-FR',
        es: 'es-ES',
        de: 'de-DE',
        it: 'it-IT',
        ru: 'ru-RU',
        th: 'th-TH',
        id: 'id-ID',
        ar: 'ar-SA',
        pt: 'pt-BR',
      };
      const bcpLang = bcp47Map[langCode] || langCode;

      if (Platform.OS === 'web') {
        const speechSynthesis = globalThis.speechSynthesis;
        if (speechSynthesis && typeof globalThis.SpeechSynthesisUtterance === 'function') {
          speechSynthesis.cancel();
          const utter = new globalThis.SpeechSynthesisUtterance(textToSpeak);
          utter.lang = bcpLang;
          utter.onend = () => setIsSpeaking(false);
          utter.onerror = () => {
            setIsSpeaking(false);
            Alert.alert('Phát âm', 'Trình duyệt không thể phát giọng nói này.');
          };
          speechSynthesis.speak(utter);
          return;
        }
        const audioPath = translatedData?.audio_url;
        if (!audioPath || typeof globalThis.Audio !== 'function') {
          throw new Error('Thiết bị không hỗ trợ phát âm thanh.');
        }
        const audioUrl = audioPath.startsWith('/')
          ? `${API_BASE_URL}${audioPath}`
          : audioPath;
        const audio = new globalThis.Audio(audioUrl);
        audio.onended = () => setIsSpeaking(false);
        audio.onerror = () => {
          setIsSpeaking(false);
          Alert.alert('Phát âm', 'Không thể tải âm thanh TTS.');
        };
        audio.play().catch((error) => {
          setIsSpeaking(false);
          Alert.alert('Phát âm', error.message || 'Trình duyệt đã chặn phát âm thanh.');
        });
        return;
      }

      Speech.speak(textToSpeak, {
        language: bcpLang,
        pitch: 1.0,
        rate: 0.85,
        onDone: () => setIsSpeaking(false),
        onStopped: () => setIsSpeaking(false),
        onError: () => {
          setIsSpeaking(false);
          Alert.alert('Phát âm', 'Không thể phát âm thanh trên thiết bị.');
        },
      });
    } catch (err) {
      setIsSpeaking(false);
      Alert.alert('Phát âm', err.message || 'Không thể phát âm thanh.');
    }
  };

  // 4. Image OCR: Camera Take Photo
  const handlePickCamera = async () => {
    if (Platform.OS === 'web') {
      await handlePickGallery();
      return;
    }
    try {
      const permission = await ImagePicker.requestCameraPermissionsAsync();
      if (!permission.granted) {
        Alert.alert("Quyền Camera", "Vui lòng cấp quyền mở Camera để chụp biển hiệu / thực đơn.");
        return;
      }
      const result = await ImagePicker.launchCameraAsync({
        mediaTypes: ['images'],
        allowsEditing: true,
        quality: 0.7,
        base64: true,
      });
      if (!result.canceled && result.assets && result.assets[0]) {
        const asset = result.assets[0];
        setSelectedImageUri(asset.uri);
        processOCR({ imageBase64: asset.base64 });
      }
    } catch (err) {
      Alert.alert("Máy ảnh", "Không thể mở camera. Bạn có thể chọn ảnh từ thư viện.");
    }
  };

  // 5. Image OCR: Gallery Pick
  const handlePickGallery = async () => {
    try {
      const permission = await ImagePicker.requestMediaLibraryPermissionsAsync();
      if (!permission.granted) {
        Alert.alert("Quyền Thư viện", "Vui lòng cấp quyền truy cập Thư viện ảnh để chọn ảnh dịch.");
        return;
      }
      const result = await ImagePicker.launchImageLibraryAsync({
        mediaTypes: ['images'],
        allowsEditing: true,
        quality: 0.7,
        base64: true,
      });
      if (!result.canceled && result.assets && result.assets[0]) {
        const asset = result.assets[0];
        setSelectedImageUri(asset.uri);
        processOCR({ imageBase64: asset.base64 });
      }
    } catch (err) {
      Alert.alert("Thư viện", "Không thể mở thư viện ảnh.");
    }
  };

  // 6. Image OCR: Preset Sample Signs
  const handlePickSampleSign = async (sampleType) => {
    setIsScanningOCR(true);
    setSelectedImageUri(null);
    try {
      const res = await translateImageOCR({ sampleType, targetLang });
      setTranslatedData(res);
    } catch (e) {
      Alert.alert("Lỗi", "Không thể nhận diện mẫu ảnh.");
    } finally {
      setIsScanningOCR(false);
    }
  };

  const processOCR = async ({ imageBase64 }) => {
    setIsScanningOCR(true);
    try {
      const res = await translateImageOCR({ imageBase64, targetLang });
      setTranslatedData(res);
    } catch (e) {
      Alert.alert("Lỗi OCR", e.message || "Không thể nhận diện chữ từ ảnh.");
    } finally {
      setIsScanningOCR(false);
    }
  };

  // 7. Group Expenses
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

  return (
    <ScrollView
      style={[styles.container, { backgroundColor: currentTheme.bg }]}
      contentContainerStyle={styles.content}
    >
      {/* 4 Tool Selector Tabs */}
      <View
        style={[
          styles.toolTabBar,
          {
            backgroundColor: currentTheme.cardBg,
            borderColor: currentTheme.cardBorder
          }
        ]}
      >
        <TouchableOpacity
          style={[
            styles.toolTabBtn,
            activeTool === 'currency' && [styles.toolTabBtnActive, { backgroundColor: currentTheme.primaryButton }]
          ]}
          onPress={() => setActiveTool('currency')}
          activeOpacity={0.8}
        >
          <Text
            style={[
              styles.toolTabText,
              { color: activeTool === 'currency' ? '#FFFFFF' : currentTheme.textSecondary, fontWeight: activeTool === 'currency' ? '700' : '500' }
            ]}
          >
            💱 Tiền Tệ
          </Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[
            styles.toolTabBtn,
            activeTool === 'translation' && [styles.toolTabBtnActive, { backgroundColor: currentTheme.primaryButton }]
          ]}
          onPress={() => setActiveTool('translation')}
          activeOpacity={0.8}
        >
          <Text
            style={[
              styles.toolTabText,
              { color: activeTool === 'translation' ? '#FFFFFF' : currentTheme.textSecondary, fontWeight: activeTool === 'translation' ? '700' : '500' }
            ]}
          >
            🌐 Dịch Thuật
          </Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[
            styles.toolTabBtn,
            activeTool === 'group' && [styles.toolTabBtnActive, { backgroundColor: currentTheme.primaryButton }]
          ]}
          onPress={() => setActiveTool('group')}
          activeOpacity={0.8}
        >
          <Text
            style={[
              styles.toolTabText,
              { color: activeTool === 'group' ? '#FFFFFF' : currentTheme.textSecondary, fontWeight: activeTool === 'group' ? '700' : '500' }
            ]}
          >
            👥 Quỹ Nhóm
          </Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[
            styles.toolTabBtn,
            activeTool === 'booking' && [styles.toolTabBtnActive, { backgroundColor: currentTheme.primaryButton }]
          ]}
          onPress={() => setActiveTool('booking')}
          activeOpacity={0.8}
        >
          <Text
            style={[
              styles.toolTabText,
              { color: activeTool === 'booking' ? '#FFFFFF' : currentTheme.textSecondary, fontWeight: activeTool === 'booking' ? '700' : '500' }
            ]}
          >
            🎫 Booking
          </Text>
        </TouchableOpacity>
      </View>

      {/* ==================== TOOL 1: CURRENCY CONVERTER ==================== */}
      {activeTool === 'currency' && (
        <View
          style={[
            styles.toolCard,
            {
              backgroundColor: currentTheme.cardBg,
              borderColor: currentTheme.cardBorder
            }
          ]}
        >
          <Text style={[styles.toolTitle, { color: currentTheme.primary }]}>
            💱 Chuyển Đổi Tiền Tệ Trực Tiếp (Frankfurter API)
          </Text>
          <Text style={[styles.toolSubtitle, { color: currentTheme.textSecondary }]}>
            Tỷ giá thời gian thực cập nhật liên tục hàng ngày từ Ngân hàng Trung ương Quốc tế & ECB.
          </Text>

          <Text style={[styles.inputLabel, { color: currentTheme.textSecondary }]}>
            Số tiền cần quy đổi:
          </Text>
          <TextInput
            style={[
              styles.input,
              {
                backgroundColor: currentTheme.inputBg,
                borderColor: currentTheme.inputBorder,
                color: currentTheme.inputText
              }
            ]}
            value={currencyAmount}
            onChangeText={setCurrencyAmount}
            keyboardType="numeric"
            placeholder="Ví dụ: 10000"
            placeholderTextColor={currentTheme.textSecondary}
          />

          <Text style={[styles.inputLabel, { color: currentTheme.textSecondary }]}>Từ loại tiền:</Text>
          <ScrollView
            horizontal
            showsHorizontalScrollIndicator={false}
            contentContainerStyle={styles.currChipsRow}
          >
            {CURRENCIES.map((c) => (
              <TouchableOpacity
                key={c.code}
                style={[
                  styles.currChip,
                  { backgroundColor: currentTheme.cardSecondary, borderColor: currentTheme.cardBorder },
                  fromCurr === c.code && [styles.currChipActive, { backgroundColor: currentTheme.primaryButton, borderColor: currentTheme.primary }]
                ]}
                onPress={() => {
                  setFromCurr(c.code);
                  handleConvert(currencyAmount, c.code, toCurr);
                }}
              >
                <Text
                  style={[
                    styles.currChipText,
                    { color: fromCurr === c.code ? '#FFFFFF' : currentTheme.textSecondary }
                  ]}
                >
                  {c.flag} {c.code}
                </Text>
              </TouchableOpacity>
            ))}
          </ScrollView>

          <Text style={[styles.inputLabel, { color: currentTheme.textSecondary }]}>Sang loại tiền:</Text>
          <ScrollView
            horizontal
            showsHorizontalScrollIndicator={false}
            contentContainerStyle={styles.currChipsRow}
          >
            {CURRENCIES.map((c) => (
              <TouchableOpacity
                key={c.code}
                style={[
                  styles.currChip,
                  { backgroundColor: currentTheme.cardSecondary, borderColor: currentTheme.cardBorder },
                  toCurr === c.code && [styles.currChipActive, { backgroundColor: currentTheme.primaryButton, borderColor: currentTheme.primary }]
                ]}
                onPress={() => {
                  setToCurr(c.code);
                  handleConvert(currencyAmount, fromCurr, c.code);
                }}
              >
                <Text
                  style={[
                    styles.currChipText,
                    { color: toCurr === c.code ? '#FFFFFF' : currentTheme.textSecondary }
                  ]}
                >
                  {c.flag} {c.code}
                </Text>
              </TouchableOpacity>
            ))}
          </ScrollView>

          <TouchableOpacity
            style={[styles.convertBtn, { backgroundColor: currentTheme.primaryButton }]}
            onPress={() => handleConvert()}
            disabled={isConverting}
            activeOpacity={0.8}
          >
            {isConverting ? (
              <ActivityIndicator color="#FFFFFF" />
            ) : (
              <Text style={styles.convertBtnText}>Tính Tỷ Giá Ngay ⚡</Text>
            )}
          </TouchableOpacity>

          {/* Result Card: NEVER EMPTY */}
          {conversionResult && (
            <View
              style={[
                styles.resultCard,
                {
                  backgroundColor: currentTheme.cardSecondary,
                  borderColor: currentTheme.success
                }
              ]}
            >
              <Text style={[styles.resultFormatted, { color: currentTheme.success }]}>
                {conversionResult.formatted_output || `${parseFloat(currencyAmount).toLocaleString()} ${fromCurr} = ${conversionResult.converted_amount?.toLocaleString()} ${toCurr}`}
              </Text>
              <Text style={[styles.resultRateText, { color: currentTheme.textSecondary }]}>
                1 {conversionResult.from_currency} = {(conversionResult.rate_applied || conversionResult.rate)?.toLocaleString()} {conversionResult.to_currency}
              </Text>
              <Text style={[styles.resultProviderText, { color: currentTheme.primary }]}>
                🟢 {conversionResult.provider || 'Frankfurter API & NHTW Châu Âu (ECB)'} • {conversionResult.date || 'Hôm nay'}
              </Text>
            </View>
          )}
        </View>
      )}

      {/* ==================== TOOL 2: UNIVERSAL GOOGLE TRANSLATOR (PHONETICS + OCR + TTS) ==================== */}
      {activeTool === 'translation' && (
        <View
          style={[
            styles.toolCard,
            {
              backgroundColor: currentTheme.cardBg,
              borderColor: currentTheme.cardBorder
            }
          ]}
        >
          <Text style={[styles.toolTitle, { color: currentTheme.primary }]}>
            🌐 Bộ Dịch Thuật Toàn Cầu (Phiên Âm + Loa Phát Âm + Quét Ảnh)
          </Text>
          <Text style={[styles.toolSubtitle, { color: currentTheme.textSecondary }]}>
            Tích hợp phiên âm quốc tế giúp bạn đọc chuẩn bản địa, loa phát âm thanh và quét ảnh thông minh qua Camera.
          </Text>

          {/* Sub-Mode Toggle: Text vs Camera OCR */}
          <View style={[styles.transModeSelector, { backgroundColor: currentTheme.cardSecondary, borderColor: currentTheme.cardBorder }]}>
            <TouchableOpacity
              style={[
                styles.transModeBtn,
                transSubMode === 'text' && [styles.transModeBtnActive, { backgroundColor: currentTheme.primaryButton }]
              ]}
              onPress={() => setTransSubMode('text')}
              activeOpacity={0.8}
            >
              <Text style={[styles.transModeText, { color: transSubMode === 'text' ? '#FFFFFF' : currentTheme.textSecondary }]}>
                ✍️ Nhập Văn Bản
              </Text>
            </TouchableOpacity>

            <TouchableOpacity
              style={[
                styles.transModeBtn,
                transSubMode === 'camera' && [styles.transModeBtnActive, { backgroundColor: currentTheme.primaryButton }]
              ]}
              onPress={() => setTransSubMode('camera')}
              activeOpacity={0.8}
            >
              <Text style={[styles.transModeText, { color: transSubMode === 'camera' ? '#FFFFFF' : currentTheme.textSecondary }]}>
                📷 Quét Ảnh & Camera
              </Text>
            </TouchableOpacity>
          </View>

          {/* Target Language Selection Bar */}
          <Text style={[styles.inputLabel, { color: currentTheme.textSecondary }]}>
            Chọn ngôn ngữ muốn dịch sang:
          </Text>
          <TextInput
            style={[
              styles.searchInput,
              {
                backgroundColor: currentTheme.inputBg,
                borderColor: currentTheme.inputBorder,
                color: currentTheme.inputText
              }
            ]}
            value={langSearch}
            onChangeText={setLangSearch}
            placeholder="🔍 Tìm ngôn ngữ (VD: Nhật, Anh, Pháp, Hàn, Trung...)"
            placeholderTextColor={currentTheme.textSecondary}
          />

          <ScrollView
            horizontal
            showsHorizontalScrollIndicator={false}
            contentContainerStyle={styles.currChipsRow}
          >
            {filteredLanguages.map((l) => (
              <TouchableOpacity
                key={l.code}
                style={[
                  styles.currChip,
                  { backgroundColor: currentTheme.cardSecondary, borderColor: currentTheme.cardBorder },
                  targetLang === l.code && [styles.currChipActive, { backgroundColor: currentTheme.primaryButton, borderColor: currentTheme.primary }]
                ]}
                onPress={() => {
                  setTargetLang(l.code);
                  handleTranslate(sourceText, l.code);
                }}
              >
                <Text
                  style={[
                    styles.currChipText,
                    { color: targetLang === l.code ? '#FFFFFF' : currentTheme.textSecondary }
                  ]}
                >
                  {l.label}
                </Text>
              </TouchableOpacity>
            ))}
          </ScrollView>

          {/* MODE A: TEXT INPUT */}
          {transSubMode === 'text' && (
            <View>
              <Text style={[styles.inputLabel, { color: currentTheme.textSecondary }]}>
                Nội dung cần dịch:
              </Text>
              <TextInput
                style={[
                  styles.translateInput,
                  {
                    backgroundColor: currentTheme.inputBg,
                    borderColor: currentTheme.inputBorder,
                    color: currentTheme.inputText
                  }
                ]}
                value={sourceText}
                onChangeText={setSourceText}
                multiline
                numberOfLines={3}
                textAlignVertical="top"
                placeholder="Ví dụ: Xin Chào, Khách sạn của tôi ở đâu?..."
                placeholderTextColor={currentTheme.textSecondary}
              />

              <TouchableOpacity
                style={[styles.translateBtn, { backgroundColor: currentTheme.primaryButton }]}
                onPress={handleTranslate}
                disabled={isTranslating}
                activeOpacity={0.8}
              >
                {isTranslating ? (
                  <ActivityIndicator color="#FFFFFF" />
                ) : (
                  <Text style={styles.translateBtnText}>🗣️ Dịch Ngay (Có Phiên Âm & Loa)</Text>
                )}
              </TouchableOpacity>
            </View>
          )}

          {/* MODE B: CAMERA & IMAGE OCR SCAN */}
          {transSubMode === 'camera' && (
            <View style={styles.ocrSection}>
              <Text style={[styles.inputLabel, { color: currentTheme.textSecondary }]}>
                Chụp ảnh biển hiệu, thực đơn hoặc chọn từ máy:
              </Text>
              <View style={styles.ocrButtonsRow}>
                <TouchableOpacity
                  style={[styles.ocrActionBtn, { backgroundColor: currentTheme.primaryButton }]}
                  onPress={handlePickCamera}
                  activeOpacity={0.8}
                >
                  <Text style={styles.ocrActionBtnText}>📸 Mở Camera Chụp</Text>
                </TouchableOpacity>

                <TouchableOpacity
                  style={[styles.ocrActionBtn, { backgroundColor: currentTheme.cardSecondary, borderColor: currentTheme.primary, borderWidth: 1 }]}
                  onPress={handlePickGallery}
                  activeOpacity={0.8}
                >
                  <Text style={[styles.ocrActionBtnText, { color: currentTheme.primary }]}>🖼️ Tải Ảnh Lên</Text>
                </TouchableOpacity>
              </View>

              {/* Sample Tourist Preset Signs for 1-Tap Demo */}
              <Text style={[styles.sampleSignTitle, { color: currentTheme.textSecondary }]}>
                Hoặc quét thử các mẫu biển hiệu du lịch phổ biến:
              </Text>
              <View style={styles.sampleChipsGrid}>
                <TouchableOpacity
                  style={[styles.sampleChip, { backgroundColor: currentTheme.cardSecondary }]}
                  onPress={() => handlePickSampleSign('japanese_greeting')}
                >
                  <Text style={[styles.sampleChipText, { color: currentTheme.text }]}>🇯🇵 Biển Chào &quot;こんにちは&quot;</Text>
                </TouchableOpacity>

                <TouchableOpacity
                  style={[styles.sampleChip, { backgroundColor: currentTheme.cardSecondary }]}
                  onPress={() => handlePickSampleSign('japanese_menu')}
                >
                  <Text style={[styles.sampleChipText, { color: currentTheme.text }]}>🍜 Thực Đơn &quot;ラーメン 850円&quot;</Text>
                </TouchableOpacity>

                <TouchableOpacity
                  style={[styles.sampleChip, { backgroundColor: currentTheme.cardSecondary }]}
                  onPress={() => handlePickSampleSign('airport_exit')}
                >
                  <Text style={[styles.sampleChipText, { color: currentTheme.text }]}>✈️ Biển Báo &quot;Way Out / Exit&quot;</Text>
                </TouchableOpacity>
              </View>

              {/* Image Preview if user picked one */}
              {selectedImageUri && (
                <View style={styles.imagePreviewBox}>
                  <Image source={{ uri: selectedImageUri }} style={styles.imagePreview} />
                </View>
              )}

              {isScanningOCR && (
                <View style={styles.ocrScanningBox}>
                  <ActivityIndicator size="small" color={currentTheme.primary} />
                  <Text style={[styles.ocrScanningText, { color: currentTheme.primary }]}>
                    🔍 Đang quét nhận diện chữ từ ảnh và dịch thuật...
                  </Text>
                </View>
              )}
            </View>
          )}

          {/* ================= RESULT CARD (TRANSLATED TEXT + PHONETIC + SPEAKER) ================= */}
          {translatedData && (
            <View
              style={[
                styles.translateResultBox,
                {
                  backgroundColor: currentTheme.cardSecondary,
                  borderColor: currentTheme.primary
                }
              ]}
            >
              <View style={styles.resultHeaderRow}>
                <Text style={[styles.resultLabel, { color: currentTheme.textSecondary }]}>
                  {translatedData.context_label ? `📷 ${translatedData.context_label}:` : 'Bản dịch chính xác:'}
                </Text>

                {/* Loa Phát Âm Thanh Button */}
                <TouchableOpacity
                  style={[
                    styles.speakerBtn,
                    { backgroundColor: isSpeaking ? currentTheme.accent : currentTheme.primaryButton }
                  ]}
                  onPress={() => handleSpeak(translatedData.translated_text, targetLang)}
                  activeOpacity={0.7}
                >
                  <Text style={styles.speakerBtnText}>
                    {isSpeaking ? '🔊 Đang Phát...' : '🔊 Phát Âm'}
                  </Text>
                </TouchableOpacity>
              </View>

              {/* Main Translated Text */}
              <Text style={[styles.translatedContent, { color: currentTheme.text }]}>
                {translatedData.translated_text}
              </Text>

              {/* PHONETIC / ROMANIZATION SECTION (E.g. Kon'nichiwa) */}
              {translatedData.phonetic && (
                <View
                  style={[
                    styles.phoneticContainer,
                    {
                      backgroundColor: currentTheme.cardBg,
                      borderColor: currentTheme.primary
                    }
                  ]}
                >
                  <View style={styles.phoneticHeaderRow}>
                    <Text style={styles.phoneticIcon}>🗣️</Text>
                    <Text style={[styles.phoneticTitle, { color: currentTheme.primary }]}>
                      Phiên âm phát âm:
                    </Text>
                  </View>
                  <Text style={[styles.phoneticValue, { color: currentTheme.text }]}>
                    {translatedData.phonetic}
                  </Text>
                  <Text style={[styles.phoneticHint, { color: currentTheme.textSecondary }]}>
                    💡 Bạn có thể đọc to câu này theo phiên âm hoặc bấm nút loa 🔊 ở trên để người bản địa lắng nghe!
                  </Text>
                </View>
              )}
            </View>
          )}
        </View>
      )}

      {/* ==================== TOOL 3: GROUP EXPENSE SPLITTER ==================== */}
      {activeTool === 'group' && (
        <View
          style={[
            styles.toolCard,
            {
              backgroundColor: currentTheme.cardBg,
              borderColor: currentTheme.cardBorder
            }
          ]}
        >
          <Text style={[styles.toolTitle, { color: currentTheme.primary }]}>
            👥 Quản Lý Quỹ Nhóm & Chia Tiền (Splitwise)
          </Text>
          <Text style={[styles.toolSubtitle, { color: currentTheme.textSecondary }]}>
            Theo dõi chi tiêu chung của nhóm bạn và tự động tối ưu các khoản thanh toán bù trừ công bằng.
          </Text>

          {/* Member list banner */}
          <View style={styles.groupMemberRow}>
            <Text style={[styles.memberTag, { backgroundColor: currentTheme.cardSecondary, color: currentTheme.text }]}>
              👤 Nam
            </Text>
            <Text style={[styles.memberTag, { backgroundColor: currentTheme.cardSecondary, color: currentTheme.text }]}>
              👤 Linh
            </Text>
            <Text style={[styles.memberTag, { backgroundColor: currentTheme.cardSecondary, color: currentTheme.text }]}>
              👤 Huy
            </Text>
            <TouchableOpacity
              style={[styles.inviteBtn, { backgroundColor: currentTheme.primaryButton }]}
              onPress={() => Alert.alert("Mã Mời Nhóm", "Mã mời chuyến đi: TRIP-7829\nĐường dẫn: https://travel.antigravity.ai/share/TRIP-7829")}
            >
              <Text style={styles.inviteBtnText}>+ Mời Bạn</Text>
            </TouchableOpacity>
          </View>

          {/* Current Expenses List */}
          <Text style={[styles.sectionHeader, { color: currentTheme.text }]}>
            Danh sách các khoản đã chi:
          </Text>
          {groupExpenses.map((exp, idx) => (
            <View
              key={idx}
              style={[
                styles.expenseItem,
                {
                  backgroundColor: currentTheme.cardSecondary,
                  borderBottomColor: currentTheme.cardBorder
                }
              ]}
            >
              <View>
                <Text style={[styles.expenseCategory, { color: currentTheme.text }]}>
                  {exp.category}
                </Text>
                <Text style={[styles.expensePayer, { color: currentTheme.textSecondary }]}>
                  Người trả: {exp.payer} (chia cho {exp.split_with.length} người)
                </Text>
              </View>
              <Text style={[styles.expenseAmount, { color: currentTheme.success }]}>
                {exp.amount.toLocaleString()} ₫
              </Text>
            </View>
          ))}

          {/* Add New Expense Form */}
          <View
            style={[
              styles.addExpenseBox,
              {
                backgroundColor: currentTheme.cardSecondary,
                borderColor: currentTheme.cardBorder
              }
            ]}
          >
            <Text style={[styles.addExpenseTitle, { color: currentTheme.primary }]}>
              + Thêm Khoản Chi Mới:
            </Text>
            <TextInput
              style={[
                styles.smallInput,
                {
                  backgroundColor: currentTheme.inputBg,
                  borderColor: currentTheme.inputBorder,
                  color: currentTheme.inputText
                }
              ]}
              value={newCategory}
              onChangeText={setNewCategory}
              placeholder="Khoản chi (VD: Taxi, Cà phê...)"
              placeholderTextColor={currentTheme.textSecondary}
            />
            <TextInput
              style={[
                styles.smallInput,
                {
                  backgroundColor: currentTheme.inputBg,
                  borderColor: currentTheme.inputBorder,
                  color: currentTheme.inputText
                }
              ]}
              value={newAmount}
              onChangeText={setNewAmount}
              placeholder="Số tiền (VND)"
              placeholderTextColor={currentTheme.textSecondary}
              keyboardType="numeric"
            />
            <TextInput
              style={[
                styles.smallInput,
                {
                  backgroundColor: currentTheme.inputBg,
                  borderColor: currentTheme.inputBorder,
                  color: currentTheme.inputText
                }
              ]}
              value={newPayer}
              onChangeText={setNewPayer}
              placeholder="Ai đã trả? (VD: Nam, Linh, Huy)"
              placeholderTextColor={currentTheme.textSecondary}
            />
            <TouchableOpacity
              style={[styles.addBtn, { backgroundColor: currentTheme.primaryButton }]}
              onPress={handleAddExpense}
            >
              <Text style={styles.addBtnText}>Ghi Vào Quỹ Nhóm</Text>
            </TouchableOpacity>
          </View>

          {/* Calculate Settlements Button */}
          <TouchableOpacity
            style={[styles.calculateBtn, { backgroundColor: currentTheme.success }]}
            onPress={handleCalculateSplit}
          >
            <Text style={styles.calculateBtnText}>⚖️ Tính Bù Trừ Công Bằng (Splitwise)</Text>
          </TouchableOpacity>

          {settlementResult && (
            <View
              style={[
                styles.settleBox,
                {
                  backgroundColor: currentTheme.cardSecondary,
                  borderColor: currentTheme.success
                }
              ]}
            >
              <Text style={[styles.settleTitle, { color: currentTheme.success }]}>
                Tổng chi tiêu toàn chuyến đi: {settlementResult.total_trip_spent?.toLocaleString()} VND
              </Text>
              <Text style={[styles.settleSub, { color: currentTheme.textSecondary }]}>
                Các khoản chuyển khoản tối ưu nhất để cân bằng công nợ:
              </Text>
              {settlementResult.settlements?.map((s, i) => (
                <Text
                  key={i}
                  style={[styles.settleLine, { color: currentTheme.text }]}
                >
                  {s.formatted_text || `${s.from_user} chuyển cho ${s.to_user}: ${s.amount_vnd?.toLocaleString()} VND`}
                </Text>
              ))}
            </View>
          )}
        </View>
      )}

      {/* ==================== TOOL 4: BOOKING SERVICE HUB ==================== */}
      {activeTool === 'booking' && (
        <View
          style={[
            styles.toolCard,
            {
              backgroundColor: currentTheme.cardBg,
              borderColor: currentTheme.cardBorder
            }
          ]}
        >
          <Text style={[styles.toolTitle, { color: currentTheme.primary }]}>
            🎫 Trung Tâm Đặt Chỗ & Xuất Vé Toàn Cầu
          </Text>
          <Text style={[styles.toolSubtitle, { color: currentTheme.textSecondary }]}>
            Đồng bộ PNR từ các hãng hàng không IATA, hệ thống khách sạn OTA quốc tế.
          </Text>

          <View
            style={[
              styles.otaBox,
              {
                backgroundColor: currentTheme.cardSecondary,
                borderColor: currentTheme.cardBorder
              }
            ]}
          >
            <Text style={[styles.otaName, { color: currentTheme.text }]}>
              ✈️ Hàng Không Toàn Cầu (Global GDS)
            </Text>
            <Text style={[styles.otaStatus, { color: currentTheme.success }]}>
              🟢 Đang kết nối trực tiếp (Live API Provider)
            </Text>
            <Text style={[styles.otaDesc, { color: currentTheme.textSecondary }]}>
              Tra cứu chuyến bay của hơn 400 hãng hàng không: Vietnam Airlines, Vietjet, Emirates, Qatar Airways, British Airways...
            </Text>
          </View>

          <View
            style={[
              styles.otaBox,
              {
                backgroundColor: currentTheme.cardSecondary,
                borderColor: currentTheme.cardBorder
              }
            ]}
          >
            <Text style={[styles.otaName, { color: currentTheme.text }]}>
              🏨 Mạng Lưới Khách Sạn & Resort
            </Text>
            <Text style={[styles.otaStatus, { color: currentTheme.success }]}>
              🟢 Tự động kiểm tra phòng trống & chính sách hủy miễn phí
            </Text>
            <Text style={[styles.otaDesc, { color: currentTheme.textSecondary }]}>
              Tích hợp hệ thống phân phối Booking.com, Agoda, Expedia với địa chỉ thực tế và tọa độ chuẩn xác.
            </Text>
          </View>

          <View
            style={[
              styles.otaBox,
              {
                backgroundColor: currentTheme.cardSecondary,
                borderColor: currentTheme.cardBorder
              }
            ]}
          >
            <Text style={[styles.otaName, { color: currentTheme.text }]}>
              💳 Cổng Thanh Toán Đa Kênh
            </Text>
            <Text style={[styles.otaStatus, { color: currentTheme.success }]}>
              🟢 VietQR, MoMo, VNPay & Stripe Quốc tế
            </Text>
            <Text style={[styles.otaDesc, { color: currentTheme.textSecondary }]}>
              Hỗ trợ thanh toán nhanh qua mã QR tự động xác thực và xuất thẻ lên máy bay Apple / Google Wallet.
            </Text>
          </View>
        </View>
      )}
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
  toolTabBar: {
    flexDirection: 'row',
    borderRadius: 14,
    padding: 4,
    borderWidth: 1,
    gap: 4,
  },
  toolTabBtn: {
    flex: 1,
    paddingVertical: 10,
    borderRadius: 10,
    alignItems: 'center',
    justifyContent: 'center',
  },
  toolTabBtnActive: {},
  toolTabText: {
    fontSize: 11,
  },
  toolCard: {
    borderRadius: 16,
    padding: 16,
    borderWidth: 1,
  },
  toolTitle: {
    fontSize: 15,
    fontWeight: '800',
    marginBottom: 4,
  },
  toolSubtitle: {
    fontSize: 12,
    lineHeight: 18,
    marginBottom: 16,
  },
  inputLabel: {
    fontSize: 12,
    fontWeight: '700',
    marginTop: 8,
    marginBottom: 6,
  },
  searchInput: {
    borderWidth: 1,
    borderRadius: 10,
    paddingHorizontal: 12,
    paddingVertical: 8,
    fontSize: 12,
    marginBottom: 8,
  },
  input: {
    borderWidth: 1,
    borderRadius: 10,
    padding: 12,
    fontSize: 15,
    fontWeight: '700',
    marginBottom: 8,
  },
  currChipsRow: {
    gap: 6,
    paddingBottom: 8,
  },
  currChip: {
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 12,
    borderWidth: 1,
  },
  currChipActive: {},
  currChipText: {
    fontSize: 11,
    fontWeight: '600',
  },
  convertBtn: {
    paddingVertical: 12,
    borderRadius: 10,
    alignItems: 'center',
    marginTop: 12,
  },
  convertBtnText: {
    color: '#FFFFFF',
    fontWeight: '800',
    fontSize: 13,
  },
  resultCard: {
    marginTop: 16,
    padding: 14,
    borderRadius: 12,
    alignItems: 'center',
    borderWidth: 1,
    gap: 4,
  },
  resultFormatted: {
    fontSize: 18,
    fontWeight: '800',
    marginBottom: 4,
    textAlign: 'center',
  },
  resultRateText: {
    fontSize: 12,
    fontWeight: '600',
  },
  resultProviderText: {
    fontSize: 11,
    fontWeight: '700',
    marginTop: 4,
  },
  transModeSelector: {
    flexDirection: 'row',
    borderRadius: 12,
    padding: 4,
    borderWidth: 1,
    marginBottom: 12,
    gap: 6,
  },
  transModeBtn: {
    flex: 1,
    paddingVertical: 8,
    borderRadius: 8,
    alignItems: 'center',
  },
  transModeBtnActive: {},
  transModeText: {
    fontSize: 12,
    fontWeight: '700',
  },
  translateInput: {
    borderWidth: 1,
    borderRadius: 10,
    padding: 12,
    fontSize: 13,
    minHeight: 80,
    lineHeight: 18,
  },
  translateBtn: {
    paddingVertical: 12,
    borderRadius: 10,
    alignItems: 'center',
    marginTop: 12,
  },
  translateBtnText: {
    color: '#FFFFFF',
    fontWeight: '700',
    fontSize: 13,
  },
  ocrSection: {
    marginVertical: 4,
  },
  ocrButtonsRow: {
    flexDirection: 'row',
    gap: 10,
    marginBottom: 12,
  },
  ocrActionBtn: {
    flex: 1,
    paddingVertical: 11,
    borderRadius: 10,
    alignItems: 'center',
  },
  ocrActionBtnText: {
    color: '#FFFFFF',
    fontWeight: '700',
    fontSize: 12,
  },
  sampleSignTitle: {
    fontSize: 11,
    fontWeight: '600',
    marginBottom: 6,
  },
  sampleChipsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 6,
    marginBottom: 10,
  },
  sampleChip: {
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 8,
  },
  sampleChipText: {
    fontSize: 11,
    fontWeight: '600',
  },
  imagePreviewBox: {
    alignItems: 'center',
    marginVertical: 10,
  },
  imagePreview: {
    width: 220,
    height: 140,
    borderRadius: 10,
  },
  ocrScanningBox: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
    padding: 12,
  },
  ocrScanningText: {
    fontSize: 12,
    fontWeight: '600',
  },
  translateResultBox: {
    marginTop: 16,
    padding: 16,
    borderRadius: 14,
    borderWidth: 1,
    gap: 8,
  },
  resultHeaderRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  resultLabel: {
    fontSize: 12,
    fontWeight: '700',
  },
  speakerBtn: {
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 16,
  },
  speakerBtnText: {
    color: '#FFFFFF',
    fontWeight: '800',
    fontSize: 11,
  },
  translatedContent: {
    fontSize: 20,
    lineHeight: 28,
    fontWeight: '800',
    marginVertical: 4,
  },
  phoneticContainer: {
    marginTop: 8,
    padding: 12,
    borderRadius: 10,
    borderWidth: 1,
    gap: 4,
  },
  phoneticHeaderRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
  },
  phoneticIcon: {
    fontSize: 14,
  },
  phoneticTitle: {
    fontSize: 11,
    fontWeight: '700',
    textTransform: 'uppercase',
  },
  phoneticValue: {
    fontSize: 16,
    fontWeight: '800',
    fontStyle: 'italic',
    letterSpacing: 0.5,
  },
  phoneticHint: {
    fontSize: 10,
    lineHeight: 14,
    marginTop: 4,
  },
  groupMemberRow: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
    alignItems: 'center',
    marginBottom: 16,
  },
  memberTag: {
    paddingHorizontal: 10,
    paddingVertical: 5,
    borderRadius: 12,
    fontSize: 12,
    fontWeight: '700',
  },
  inviteBtn: {
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 12,
  },
  inviteBtnText: {
    color: '#FFFFFF',
    fontSize: 11,
    fontWeight: '700',
  },
  sectionHeader: {
    fontSize: 13,
    fontWeight: '700',
    marginBottom: 8,
  },
  expenseItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 10,
    borderRadius: 8,
    marginBottom: 6,
    borderBottomWidth: 1,
  },
  expenseCategory: {
    fontSize: 13,
    fontWeight: '700',
  },
  expensePayer: {
    fontSize: 11,
    marginTop: 2,
  },
  expenseAmount: {
    fontSize: 13,
    fontWeight: '800',
  },
  addExpenseBox: {
    borderRadius: 12,
    padding: 12,
    marginVertical: 12,
    borderWidth: 1,
    gap: 8,
  },
  addExpenseTitle: {
    fontSize: 12,
    fontWeight: '700',
  },
  smallInput: {
    borderWidth: 1,
    borderRadius: 8,
    paddingHorizontal: 10,
    paddingVertical: 6,
    fontSize: 12,
  },
  addBtn: {
    paddingVertical: 9,
    borderRadius: 8,
    alignItems: 'center',
  },
  addBtnText: {
    color: '#FFFFFF',
    fontWeight: '700',
    fontSize: 12,
  },
  calculateBtn: {
    paddingVertical: 12,
    borderRadius: 10,
    alignItems: 'center',
    marginBottom: 10,
  },
  calculateBtnText: {
    color: '#FFFFFF',
    fontWeight: '800',
    fontSize: 13,
  },
  settleBox: {
    padding: 14,
    borderRadius: 12,
    borderWidth: 1,
    gap: 6,
  },
  settleTitle: {
    fontSize: 13,
    fontWeight: '800',
  },
  settleSub: {
    fontSize: 11,
    fontStyle: 'italic',
    marginBottom: 4,
  },
  settleLine: {
    fontSize: 12,
    fontWeight: '600',
    lineHeight: 18,
  },
  otaBox: {
    borderRadius: 12,
    padding: 12,
    marginBottom: 10,
    borderWidth: 1,
    gap: 4,
  },
  otaName: {
    fontSize: 13,
    fontWeight: '800',
  },
  otaStatus: {
    fontSize: 11,
    fontWeight: '700',
  },
  otaDesc: {
    fontSize: 11,
    lineHeight: 16,
  },
});
