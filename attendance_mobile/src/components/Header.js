// components/Header.js
// Top-of-screen header. Pass a role to tint the accent bar, so Student,
// Faculty, and Admin screens feel related but distinguishable at a glance.
//
// Usage: <Header title="My Courses" subtitle="Faculty" role="faculty" />

import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { colors, typography, spacing } from '../theme';

const ROLE_COLORS = {
  student: colors.roleStudent,
  faculty: colors.roleFaculty,
  admin: colors.roleAdmin,
};

export default function Header({ title, subtitle, role, right }) {
  const accent = ROLE_COLORS[role] || colors.primary;

  return (
    <View style={styles.wrapper}>
      <View style={[styles.accentBar, { backgroundColor: accent }]} />
      <View style={styles.textBlock}>
        <Text style={styles.title}>{title}</Text>
        {subtitle ? (
          <Text style={[styles.subtitle, { color: accent }]}>{subtitle}</Text>
        ) : null}
      </View>
      {right ? <View>{right}</View> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  wrapper: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: spacing.md,
  },
  accentBar: {
    width: 4,
    height: 32,
    borderRadius: 2,
    marginRight: spacing.sm,
  },
  textBlock: {
    flex: 1,
  },
  title: {
    ...typography.h2,
    color: colors.textPrimary,
  },
  subtitle: {
    ...typography.label,
    marginTop: 2,
  },
});