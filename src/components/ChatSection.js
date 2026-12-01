import React, { useState, useRef, useEffect } from 'react';
import {
  StyleSheet,
  View,
  Text,
  TextInput,
  TouchableOpacity,
  ScrollView,
  ActivityIndicator,
  KeyboardAvoidingView,
  Platform
} from 'react-native';

export default function ChatSection({
  messages,
  onSendMessage,
  isLoading,
  strings,
  onViewItinerary,
  theme
}) {
  const [inputText, setInputText] = useState('');
  const scrollViewRef = useRef(null);

  const currentTheme = theme || {
    bg: '#0F172A',
    cardBg: '#1E293B',
    cardBorder: '#334155',
    text: '#F8FAFC',
    textSecondary: '#94A3B8',
    primary: '#38BDF8',
    primaryButton: '#2563EB',
    bubbleUser: '#2563EB',
    bubbleUserText: '#FFFFFF',
    bubbleAgent: '#1E293B',
    bubbleAgentText: '#F1F5F9',
    inputBg: '#0F172A',
    inputBorder: '#475569',
    inputText: '#F8FAFC',
  };

  const quickPrompts = [
    "Đi từ Tp.HCM đến Liverpool từ ngày 25-7 đến 5-8, ngân sách 10000 bảng anh, thích ăn uống và văn hóa",
    "Đi từ Hà Nội đến New York từ ngày 01-12 đến 06-12, ngân sách 3500 USD",
    "Hỏi tỷ giá: 10000 bảng anh đổi ra bao nhiêu VND?",
    "Trời đang mưa, có thể thay đổi lịch trình sang địa điểm trong nhà không?"
  ];

  useEffect(() => {
    scrollViewRef.current?.scrollToEnd({ animated: true });
  }, [messages, isLoading]);

  const handleSend = () => {
    if (!inputText.trim() || isLoading) return;
    onSendMessage(inputText);
    setInputText('');
  };

  const handleSelectQuickPrompt = (prompt) => {
    setInputText(prompt);
  };

  return (
    <KeyboardAvoidingView
      style={[styles.container, { backgroundColor: currentTheme.bg }]}
      behavior={Platform.OS === 'ios' ? 'padding' : undefined}
      keyboardVerticalOffset={Platform.OS === 'ios' ? 90 : 0}
    >
      <ScrollView
        ref={scrollViewRef}
        style={styles.messagesScroll}
        contentContainerStyle={styles.messagesContainer}
      >
        {messages.map((msg, index) => {
          const isUser = msg.role === 'user';
          return (
            <View
              key={index}
              style={[
                styles.messageBubble,
                isUser
                  ? [styles.userBubble, { backgroundColor: currentTheme.bubbleUser }]
                  : [
                      styles.assistantBubble,
                      {
                        backgroundColor: currentTheme.bubbleAgent,
                        borderColor: currentTheme.cardBorder
                      }
                    ]
              ]}
            >
              <Text
                style={[
                  styles.bubbleAuthor,
                  { color: isUser ? '#E0F2FE' : currentTheme.textSecondary }
                ]}
              >
                {isUser ? '👤 Bạn' : '🤖 AI Travel Agent'}
              </Text>
              <Text
                style={[
                  styles.bubbleText,
                  { color: isUser ? currentTheme.bubbleUserText : currentTheme.bubbleAgentText }
                ]}
              >
                {msg.content}
              </Text>

              {!isUser && msg.hasItinerary && (
                <TouchableOpacity
                  style={[styles.viewItineraryBtn, { backgroundColor: currentTheme.primary }]}
                  onPress={onViewItinerary}
                  activeOpacity={0.8}
                >
                  <Text style={styles.viewItineraryBtnText}>
                    👉 Xem Toàn Bộ Lịch Trình Chi Tiết
                  </Text>
                </TouchableOpacity>
              )}
            </View>
          );
        })}

        {isLoading && (
          <View
            style={[
              styles.loadingBubble,
              {
                backgroundColor: currentTheme.cardBg,
                borderColor: currentTheme.primary
              }
            ]}
          >
            <ActivityIndicator size="small" color={currentTheme.primary} />
            <Text style={[styles.loadingText, { color: currentTheme.primary }]}>
              {strings.thinking}
            </Text>
          </View>
        )}
      </ScrollView>

      {/* Quick Prompts Bar */}
      <View
        style={[
          styles.quickPromptsSection,
          {
            backgroundColor: currentTheme.cardBg,
            borderTopColor: currentTheme.cardBorder
          }
        ]}
      >
        <Text style={[styles.quickPromptsLabel, { color: currentTheme.textSecondary }]}>
          {strings.quickPrompts}
        </Text>
        <ScrollView
          horizontal
          showsHorizontalScrollIndicator={false}
          contentContainerStyle={styles.quickPromptsRow}
        >
          {quickPrompts.map((p, idx) => (
            <TouchableOpacity
              key={idx}
              style={[
                styles.quickChip,
                {
                  backgroundColor: currentTheme.bg,
                  borderColor: currentTheme.cardBorder
                }
              ]}
              onPress={() => handleSelectQuickPrompt(p)}
              activeOpacity={0.7}
            >
              <Text
                style={[styles.quickChipText, { color: currentTheme.text }]}
                numberOfLines={1}
              >
                {p}
              </Text>
            </TouchableOpacity>
          ))}
        </ScrollView>
      </View>

      {/* 3-Line Expandable Input Box */}
      <View
        style={[
          styles.inputArea,
          {
            backgroundColor: currentTheme.cardBg,
            borderTopColor: currentTheme.cardBorder
          }
        ]}
      >
        <TextInput
          style={[
            styles.textInputMultiLine,
            {
              backgroundColor: currentTheme.inputBg,
              borderColor: currentTheme.inputBorder,
              color: currentTheme.inputText
            }
          ]}
          placeholder={strings.chatPlaceholder}
          placeholderTextColor={currentTheme.textSecondary}
          value={inputText}
          onChangeText={setInputText}
          multiline={true}
          numberOfLines={3}
          textAlignVertical="top"
          editable={!isLoading}
        />
        <TouchableOpacity
          style={[
            styles.sendButton,
            { backgroundColor: currentTheme.primaryButton },
            (!inputText.trim() || isLoading) && styles.sendButtonDisabled
          ]}
          onPress={handleSend}
          disabled={!inputText.trim() || isLoading}
          activeOpacity={0.8}
        >
          <Text style={styles.sendButtonText}>{strings.send} 🚀</Text>
        </TouchableOpacity>
      </View>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  messagesScroll: {
    flex: 1,
  },
  messagesContainer: {
    padding: 16,
    paddingBottom: 24,
    gap: 12,
  },
  messageBubble: {
    padding: 14,
    borderRadius: 16,
    maxWidth: '92%',
  },
  userBubble: {
    alignSelf: 'flex-end',
    borderBottomRightRadius: 4,
  },
  assistantBubble: {
    alignSelf: 'flex-start',
    borderBottomLeftRadius: 4,
    borderWidth: 1,
  },
  bubbleAuthor: {
    fontSize: 11,
    fontWeight: '700',
    marginBottom: 4,
  },
  bubbleText: {
    fontSize: 14,
    lineHeight: 21,
  },
  viewItineraryBtn: {
    marginTop: 10,
    paddingVertical: 8,
    paddingHorizontal: 12,
    borderRadius: 8,
    alignItems: 'center',
  },
  viewItineraryBtnText: {
    color: '#FFFFFF',
    fontWeight: '700',
    fontSize: 12,
  },
  loadingBubble: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
    padding: 14,
    borderRadius: 16,
    alignSelf: 'flex-start',
    maxWidth: '85%',
    borderWidth: 1,
  },
  loadingText: {
    fontSize: 13,
    fontWeight: '500',
    flex: 1,
  },
  quickPromptsSection: {
    paddingVertical: 8,
    paddingHorizontal: 12,
    borderTopWidth: 1,
  },
  quickPromptsLabel: {
    fontSize: 11,
    fontWeight: '600',
    marginBottom: 6,
  },
  quickPromptsRow: {
    gap: 8,
    paddingBottom: 4,
  },
  quickChip: {
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 14,
    borderWidth: 1,
    maxWidth: 280,
  },
  quickChipText: {
    fontSize: 12,
  },
  inputArea: {
    padding: 12,
    borderTopWidth: 1,
    gap: 8,
  },
  textInputMultiLine: {
    borderWidth: 1,
    borderRadius: 12,
    padding: 12,
    fontSize: 14,
    minHeight: 76,
    maxHeight: 120,
    lineHeight: 20,
  },
  sendButton: {
    paddingVertical: 12,
    borderRadius: 10,
    alignItems: 'center',
    justifyContent: 'center',
  },
  sendButtonDisabled: {
    opacity: 0.5,
  },
  sendButtonText: {
    color: '#FFFFFF',
    fontWeight: '700',
    fontSize: 14,
  },
});
