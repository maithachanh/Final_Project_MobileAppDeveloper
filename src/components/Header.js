import React from 'react';
import { StyleSheet, View, Text, TouchableOpacity } from 'react-native';

const LANGUAGES = [
  { code: 'vi', label: '🇻🇳 VN' },
  { code: 'en', label: '🇬🇧 EN' },
  { code: 'fr', label: '🇫🇷 FR' },
  { code: 'ja', label: '🇯🇵 JA' }
];

export default function Header({ currentLang, onSelectLang, strings, theme, onToggleTheme }) {
  const currentTheme = theme || {
    isDark: true,
    headerBg: '#0F172A',
    headerBorder: '#1E293B',
    primary: '#38BDF8',
    textSecondary: '#94A3B8',
    cardSecondary: '#1E293B',
    primaryButton: '#2563EB',
  };

  return (
    <View style={[styles.headerContainer, { backgroundColor: currentTheme.headerBg, borderBottomColor: currentTheme.headerBorder }]}>
      <View style={styles.titleRow}>
        <View style={styles.branding}>
          <Text style={[styles.appTitle, { color: currentTheme.primary }]}>✈️ {strings.appTitle}</Text>
          <Text style={[styles.appSubtitle, { color: currentTheme.textSecondary }]}>{strings.appSubtitle}</Text>
        </View>

        <View style={styles.actionsRow}>
          {/* Light / Dark Mode Toggle (☀️ / 🌙) */}
          <TouchableOpacity
            onPress={onToggleTheme}
            style={[styles.themeToggleBtn, { backgroundColor: currentTheme.cardSecondary, borderColor: currentTheme.headerBorder }]}
            activeOpacity={0.7}
          >
            <Text style={styles.themeIcon}>{currentTheme.isDark ? '☀️' : '🌙'}</Text>
            <Text style={[styles.themeLabel, { color: currentTheme.textSecondary }]}>
              {currentTheme.isDark ? 'Light' : 'Dark'}
            </Text>
          </TouchableOpacity>

          {/* Language Selector */}
          <View style={[styles.langSelector, { backgroundColor: currentTheme.cardSecondary }]}>
            {LANGUAGES.map((lang) => {
              const isSelected = currentLang === lang.code;
              return (
                <TouchableOpacity
                  key={lang.code}
                  onPress={() => onSelectLang(lang.code)}
                  style={[
                    styles.langBadge,
                    isSelected && [styles.langBadgeActive, { backgroundColor: currentTheme.primaryButton }]
                  ]}
                  activeOpacity={0.7}
                >
                  <Text style={[styles.langText, { color: isSelected ? '#FFFFFF' : currentTheme.textSecondary }]}>
                    {lang.label}
                  </Text>
                </TouchableOpacity>
              );
            })}
          </View>
        </View>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  headerContainer: {
    paddingTop: 45,
    paddingBottom: 15,
    paddingHorizontal: 16,
    borderBottomWidth: 1,
  },
  titleRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    flexWrap: 'wrap',
    gap: 10,
  },
  branding: {
    flex: 1,
    minWidth: 160,
  },
  appTitle: {
    fontSize: 19,
    fontWeight: '800',
    letterSpacing: 0.5,
  },
  appSubtitle: {
    fontSize: 11,
    marginTop: 2,
  },
  actionsRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  themeToggleBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 8,
    paddingVertical: 5,
    borderRadius: 16,
    borderWidth: 1,
    gap: 4,
  },
  themeIcon: {
    fontSize: 14,
  },
  themeLabel: {
    fontSize: 11,
    fontWeight: '700',
  },
  langSelector: {
    flexDirection: 'row',
    borderRadius: 20,
    padding: 3,
  },
  langBadge: {
    paddingHorizontal: 7,
    paddingVertical: 5,
    borderRadius: 16,
  },
  langBadgeActive: {},
  langText: {
    fontSize: 11,
    fontWeight: '600',
  },
});
