import React from 'react';
import { StyleSheet, View, Text, TouchableOpacity } from 'react-native';

const LANGUAGES = [
  { code: 'vi', label: '🇻🇳 VN' },
  { code: 'en', label: '🇬🇧 EN' },
  { code: 'fr', label: '🇫🇷 FR' },
  { code: 'ja', label: '🇯🇵 JA' }
];

export default function Header({ currentLang, onSelectLang, strings }) {
  return (
    <View style={styles.headerContainer}>
      <View style={styles.titleRow}>
        <View style={styles.branding}>
          <Text style={styles.appTitle}>✈️ {strings.appTitle}</Text>
          <Text style={styles.appSubtitle}>{strings.appSubtitle}</Text>
        </View>

        <View style={styles.langSelector}>
          {LANGUAGES.map((lang) => {
            const isSelected = currentLang === lang.code;
            return (
              <TouchableOpacity
                key={lang.code}
                onPress={() => onSelectLang(lang.code)}
                style={[styles.langBadge, isSelected && styles.langBadgeActive]}
                activeOpacity={0.7}
              >
                <Text style={[styles.langText, isSelected && styles.langTextActive]}>
                  {lang.label}
                </Text>
              </TouchableOpacity>
            );
          })}
        </View>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  headerContainer: {
    backgroundColor: '#0F172A',
    paddingTop: 45,
    paddingBottom: 15,
    paddingHorizontal: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#1E293B',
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
    minWidth: 200,
  },
  appTitle: {
    fontSize: 20,
    fontWeight: '800',
    color: '#38BDF8',
    letterSpacing: 0.5,
  },
  appSubtitle: {
    fontSize: 11,
    color: '#94A3B8',
    marginTop: 2,
  },
  langSelector: {
    flexDirection: 'row',
    backgroundColor: '#1E293B',
    borderRadius: 20,
    padding: 3,
  },
  langBadge: {
    paddingHorizontal: 8,
    paddingVertical: 5,
    borderRadius: 16,
  },
  langBadgeActive: {
    backgroundColor: '#2563EB',
  },
  langText: {
    fontSize: 12,
    color: '#94A3B8',
    fontWeight: '600',
  },
  langTextActive: {
    color: '#FFFFFF',
    fontWeight: '700',
  },
});
