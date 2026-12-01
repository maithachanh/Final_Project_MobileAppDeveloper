import React from 'react';
import { StyleSheet, View, Text, TouchableOpacity } from 'react-native';

export default function NavigationTabs({ activeTab, onSelectTab, strings, hasItinerary, theme }) {
  const currentTheme = theme || {
    navBg: '#0F172A',
    navBorder: '#1E293B',
    cardBg: '#1E293B',
    primaryButton: '#2563EB',
    textSecondary: '#94A3B8',
  };

  const tabs = [
    { key: 'chat', label: `💬 ${strings.tabChat}` },
    { 
      key: 'itinerary', 
      label: `📋 ${strings.tabItinerary}`,
      badge: hasItinerary ? '✓' : null 
    },
    { key: 'tools', label: `🧰 ${strings.tabTools}` }
  ];

  return (
    <View style={[styles.tabContainer, { backgroundColor: currentTheme.navBg, borderBottomColor: currentTheme.navBorder }]}>
      {tabs.map((tab) => {
        const isActive = activeTab === tab.key;
        return (
          <TouchableOpacity
            key={tab.key}
            style={[
              styles.tabButton,
              { backgroundColor: isActive ? currentTheme.primaryButton : currentTheme.cardBg }
            ]}
            onPress={() => onSelectTab(tab.key)}
            activeOpacity={0.8}
          >
            <Text style={[
              styles.tabText,
              { color: isActive ? '#FFFFFF' : currentTheme.textSecondary, fontWeight: isActive ? '700' : '600' }
            ]}>
              {tab.label}
            </Text>
            {tab.badge && (
              <View style={styles.badge}>
                <Text style={styles.badgeText}>{tab.badge}</Text>
              </View>
            )}
          </TouchableOpacity>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  tabContainer: {
    flexDirection: 'row',
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderBottomWidth: 1,
    gap: 8,
  },
  tabButton: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 10,
    paddingHorizontal: 8,
    borderRadius: 12,
  },
  tabText: {
    fontSize: 12,
  },
  badge: {
    marginLeft: 4,
    backgroundColor: '#10B981',
    borderRadius: 10,
    width: 16,
    height: 16,
    alignItems: 'center',
    justifyContent: 'center',
  },
  badgeText: {
    color: '#FFFFFF',
    fontSize: 10,
    fontWeight: '800',
  },
});
