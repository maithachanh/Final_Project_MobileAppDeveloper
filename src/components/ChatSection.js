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
  onViewItinerary
}) {
  const [inputText, setInputText] = useState('');
  const scrollViewRef = useRef(null);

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
      style={styles.container}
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
                isUser ? styles.userBubble : styles.assistantBubble
              ]}
            >
              <Text style={styles.bubbleAuthor}>
                {isUser ? '👤 Bạn' : '🤖 AI Travel Agent'}
              </Text>
              <Text style={[styles.bubbleText, isUser && styles.userBubbleText]}>
                {msg.content}
              </Text>

              {!isUser && msg.hasItinerary && (
                <TouchableOpacity
                  style={styles.viewItineraryBtn}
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
          <View style={styles.loadingBubble}>
            <ActivityIndicator size="small" color="#38BDF8" />
            <Text style={styles.loadingText}>{strings.thinking}</Text>
          </View>
        )}
      </ScrollView>

      {/* Quick Prompts Bar */}
      <View style={styles.quickPromptsSection}>
        <Text style={styles.quickPromptsLabel}>{strings.quickPrompts}</Text>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.quickPromptsRow}>
          {quickPrompts.map((p, idx) => (
            <TouchableOpacity
              key={idx}
              style={styles.quickChip}
              onPress={() => handleSelectQuickPrompt(p)}
              activeOpacity={0.7}
            >
              <Text style={styles.quickChipText} numberOfLines={1}>
                {p}
              </Text>
            </TouchableOpacity>
          ))}
        </ScrollView>
      </View>

      {/* 3-Line Expandable Input Box */}
      <View style={styles.inputArea}>
        <TextInput
          style={styles.textInputMultiLine}
          placeholder={strings.chatPlaceholder}
          placeholderTextColor="#94A3B8"
          value={inputText}
          onChangeText={setInputText}
          multiline={true}
          numberOfLines={3}
          textAlignVertical="top"
          editable={!isLoading}
        />
        <TouchableOpacity
          style={[styles.sendButton, (!inputText.trim() || isLoading) && styles.sendButtonDisabled]}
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
    backgroundColor: '#0F172A',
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
    backgroundColor: '#2563EB',
    borderBottomRightRadius: 4,
  },
  assistantBubble: {
    alignSelf: 'flex-start',
    backgroundColor: '#1E293B',
    borderBottomLeftRadius: 4,
    borderWidth: 1,
    borderColor: '#334155',
  },
  bubbleAuthor: {
    fontSize: 11,
    fontWeight: '700',
    color: '#94A3B8',
    marginBottom: 4,
  },
  bubbleText: {
    fontSize: 14,
    lineHeight: 21,
    color: '#F8FAFC',
  },
  userBubbleText: {
    color: '#FFFFFF',
  },
  viewItineraryBtn: {
    marginTop: 10,
    backgroundColor: '#0284C7',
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
    backgroundColor: '#1E293B',
    padding: 14,
    borderRadius: 16,
    alignSelf: 'flex-start',
    maxWidth: '85%',
    borderWidth: 1,
    borderColor: '#38BDF8',
  },
  loadingText: {
    color: '#38BDF8',
    fontSize: 13,
    fontWeight: '500',
    flex: 1,
  },
  quickPromptsSection: {
    backgroundColor: '#1E293B',
    paddingVertical: 8,
    paddingHorizontal: 12,
    borderTopWidth: 1,
    borderTopColor: '#334155',
  },
  quickPromptsLabel: {
    color: '#94A3B8',
    fontSize: 11,
    fontWeight: '600',
    marginBottom: 6,
  },
  quickPromptsRow: {
    gap: 8,
    paddingBottom: 4,
  },
  quickChip: {
    backgroundColor: '#0F172A',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 14,
    borderWidth: 1,
    borderColor: '#475569',
    maxWidth: 280,
  },
  quickChipText: {
    color: '#E2E8F0',
    fontSize: 12,
  },
  inputArea: {
    backgroundColor: '#1E293B',
    padding: 12,
    borderTopWidth: 1,
    borderTopColor: '#334155',
    gap: 8,
  },
  textInputMultiLine: {
    backgroundColor: '#0F172A',
    borderWidth: 1,
    borderColor: '#475569',
    borderRadius: 12,
    padding: 12,
    color: '#F8FAFC',
    fontSize: 14,
    minHeight: 76,
    maxHeight: 120,
    lineHeight: 20,
  },
  sendButton: {
    backgroundColor: '#2563EB',
    paddingVertical: 12,
    borderRadius: 10,
    alignItems: 'center',
    justifyContent: 'center',
  },
  sendButtonDisabled: {
    backgroundColor: '#475569',
    opacity: 0.6,
  },
  sendButtonText: {
    color: '#FFFFFF',
    fontWeight: '700',
    fontSize: 14,
  },
});
