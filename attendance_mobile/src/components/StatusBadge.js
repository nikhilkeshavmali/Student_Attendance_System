//// components/StatusBadge.js
//// The single most-reused component in this app — every roster row and
//// history entry shows one of these. Keeping it centralized means changing
//// the look of "FLAGGED" once updates it everywhere.
////
//// Usage: <StatusBadge status="PRESENT" />  // or "FLAGGED" / "ABSENT"
//
//import React from 'react';
//import { View, Text, StyleSheet } from 'react-native';
//import { colors, typography, spacing, radius } from '../theme';
//
//const STATUS_MAP = {
//  PRESENT: { bg: colors.presentBg, text: colors.present, label: 'Present' },
//  FLAGGED: { bg: colors.flaggedBg, text: colors.flagged, label: 'Flagged' },
//  ABSENT: { bg: colors.absentBg, text: colors.absent, label: 'Absent' },
//};
//
//export default function StatusBadge({ status }) {
//  const s = STATUS_MAP[status] || STATUS_MAP.ABSENT;
//  return (
//    <View style={[styles.badge, { backgroundColor: s.bg }]}>
//      <View style={[styles.dot, { backgroundColor: s.text }]} />
//      <Text style={[styles.text, { color: s.text }]}>{s.label}</Text>
//    </View>
//  );
//}
//
//const styles = StyleSheet.create({
//  badge: {
//    flexDirection: 'row',
//    alignItems: 'center',
//    alignSelf: 'flex-start',
//    paddingVertical: spacing.xs / 2,
//    paddingHorizontal: spacing.sm,
//    borderRadius: radius.pill,
//  },
//  dot: {
//    width: 6,
//    height: 6,
//    borderRadius: 3,
//    marginRight: spacing.xs,
//  },
//  text: {
//    ...typography.label,
//    textTransform: 'none',
//  },
//});

// components/StatusBadge.js
// The single most-reused component in this app — every roster row and
// history entry shows one of these. Keeping it centralized means changing
// the look of "FLAGGED" once updates it everywhere.
//
// Usage: <StatusBadge status="PRESENT" />  // or "FLAGGED" / "ABSENT"

import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { colors, typography, spacing, radius } from '../theme';

const STATUS_MAP = {
  PRESENT: { bg: colors.presentBg, text: colors.present, label: 'Present', icon: '✓' },
  FLAGGED: { bg: colors.flaggedBg, text: colors.flagged, label: 'Flagged', icon: '⚠' },
  ABSENT: { bg: colors.absentBg, text: colors.absent, label: 'Absent', icon: '○' },
};

export default function StatusBadge({ status }) {
  const s = STATUS_MAP[status] || STATUS_MAP.ABSENT;
  return (
    <View style={[styles.badge, { backgroundColor: s.bg }]}>
      <Text style={[styles.icon, { color: s.text }]}>{s.icon}</Text>
      <Text style={[styles.text, { color: s.text }]}>{s.label}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  badge: {
    flexDirection: 'row',
    alignItems: 'center',
    alignSelf: 'flex-start',
    paddingVertical: spacing.xs / 2,
    paddingHorizontal: spacing.sm,
    borderRadius: radius.pill,
  },
  icon: {
    fontSize: 11,
    fontWeight: '700',
    marginRight: spacing.xs,
  },
  text: {
    ...typography.label,
    textTransform: 'none',
  },
});