import React, { useEffect, useState } from 'react';
import { StyleSheet, SafeAreaView, View, StatusBar } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import * as Crypto from 'expo-crypto';
import Header from './src/components/Header';
import NavigationTabs from './src/components/NavigationTabs';
import ChatSection from './src/components/ChatSection';
import ItinerarySection from './src/components/ItinerarySection';
import ToolsSection from './src/components/ToolsSection';
import { TRANSLATIONS } from './src/constants/translations';
import { THEMES } from './src/constants/theme';
import { chatWithAgent, getSessionHistory } from './src/constants/api';

export default function App() {
  const [sessionId, setSessionId] = useState(null);
  const [themeMode, setThemeMode] = useState('dark');
  const [currentLang, setCurrentLang] = useState('vi');
  const [activeTab, setActiveTab] = useState('chat');
  const [isLoading, setIsLoading] = useState(false);
  const [currentItinerary, setCurrentItinerary] = useState(null);

  useEffect(() => {
    let active = true;

    const restoreSession = async () => {
      let id;
      try {
        id = await AsyncStorage.getItem('travel-agent-session-id');
        if (!id) {
          id = Crypto.randomUUID();
          await AsyncStorage.setItem('travel-agent-session-id', id);
        }
      } catch (error) {
        console.warn('Could not persist the guest session ID:', error);
        id = Crypto.randomUUID();
      }

      if (!active) return;
      setSessionId(id);

      try {
        const history = await getSessionHistory(id);
        if (!active) return;
        if (history.messages?.length) setMessages(history.messages);
        if (history.itinerary) setCurrentItinerary(history.itinerary);
      } catch (error) {
        console.warn('Could not restore chat history:', error);
      }
    };

    restoreSession();
    return () => {
      active = false;
    };
  }, []);

  const theme = THEMES[themeMode] || THEMES.dark;
  const strings = TRANSLATIONS[currentLang] || TRANSLATIONS.vi;

  const toggleTheme = () => {
    setThemeMode((prev) => (prev === 'dark' ? 'light' : 'dark'));
  };

  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: '👋 Xin chào! Tôi là AI Travel Agent - Chuyên gia tự lập kế hoạch tour, đặt chuyến bay, khách sạn và hỗ trợ khách du lịch theo thời gian thực trên toàn cầu.\n\nHãy cho tôi biết điểm xuất phát, nơi bạn muốn đến, số ngày/thời gian và ngân sách dự kiến của bạn nhé!',
      hasItinerary: false
    }
  ]);

  const handleSendMessage = async (text) => {
    if (!sessionId) return;
    const userMsg = { role: 'user', content: text };
    setMessages((prev) => [...prev, userMsg]);
    setIsLoading(true);

    try {
      const response = await chatWithAgent(text, sessionId);
      const hasItin = !!response.itinerary?.days?.length;

      if (hasItin) {
        setCurrentItinerary(response.itinerary);
      }

      const assistantMsg = {
        role: 'assistant',
        content: response.reply,
        hasItinerary: hasItin
      };

      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: 'Xin lỗi, đã xảy ra sự cố khi kết nối với AI Agent. Vui lòng kiểm tra kết nối mạng và thử lại sau.',
          hasItinerary: false
        }
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleViewItinerary = () => {
    setActiveTab('itinerary');
  };

  return (
    <SafeAreaView style={[styles.safeArea, { backgroundColor: theme.bg }]}>
      <StatusBar
        barStyle={theme.isDark ? "light-content" : "dark-content"}
        backgroundColor={theme.headerBg}
      />
      <View style={[styles.rootContainer, { backgroundColor: theme.bg }]}>
        {/* Global Header with Light/Dark Mode (☀️/🌙) & Language Selector */}
        <Header
          currentLang={currentLang}
          onSelectLang={setCurrentLang}
          strings={strings}
          theme={theme}
          onToggleTheme={toggleTheme}
        />

        {/* 3-Section Navigation Bar */}
        <NavigationTabs
          activeTab={activeTab}
          onSelectTab={setActiveTab}
          strings={strings}
          hasItinerary={!!currentItinerary}
          theme={theme}
        />

        {/* Main 3-Panel View */}
        <View style={styles.mainContent}>
          {activeTab === 'chat' && (
            <ChatSection
              messages={messages}
              onSendMessage={handleSendMessage}
              isLoading={isLoading}
              strings={strings}
              onViewItinerary={handleViewItinerary}
              theme={theme}
            />
          )}

          {activeTab === 'itinerary' && (
            <ItinerarySection
              itinerary={currentItinerary}
              sessionId={sessionId}
              strings={strings}
              onBackToChat={() => setActiveTab('chat')}
              onItineraryUpdate={setCurrentItinerary}
              theme={theme}
            />
          )}

          {activeTab === 'tools' && (
            <ToolsSection strings={strings} theme={theme} />
          )}
        </View>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safeArea: {
    flex: 1,
  },
  rootContainer: {
    flex: 1,
  },
  mainContent: {
    flex: 1,
  },
});
