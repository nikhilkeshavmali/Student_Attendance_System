// components/Card.js
// Generic surface container — use for list rows, session summaries,
// course tiles, roster entries, etc.
// Usage: <Card><Text>...</Text></Card>

import React from 'react';
import { View, StyleSheet } from 'react-native';
import { colors, spacing, radius, shadow } from '../theme';

export default function Card({ children, style, noPadding = false }) {
  return (
    <View style={[styles.card, noPadding && { padding: 0 }, style]}>
      {children}
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: colors.surface,
    borderRadius: radius.md,
    padding: spacing.md,
    marginBottom: spacing.md,
    borderWidth: 1,
    borderColor: colors.border,
    ...shadow.card,
  },
});