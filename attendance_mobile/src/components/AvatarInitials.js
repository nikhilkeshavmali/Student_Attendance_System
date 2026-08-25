// components/AvatarInitials.js
// Simple initials-based avatar — no image upload system, per Step 15 §16.
// Usage: <AvatarInitials name="Nikhil Mali" role="student" />

import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { colors, typography } from '../theme';

const ROLE_COLORS = {
  student: colors.roleStudent,
  faculty: colors.roleFaculty,
  admin: colors.roleAdmin,
};

function getInitials(name) {
  if (!name) return '?';
  const parts = name.trim().split(/\s+/);
  if (parts.length === 1) return parts[0][0].toUpperCase();
  return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
}

export default function AvatarInitials({ name, role, size = 72 }) {
  const bg = ROLE_COLORS[role] || colors.primary;
  return (
    <View
      style={[
        styles.circle,
        { width: size, height: size, borderRadius: size / 2, backgroundColor: bg },
      ]}
    >
      <Text style={[styles.text, { fontSize: size * 0.36 }]}>{getInitials(name)}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  circle: {
    alignItems: 'center',
    justifyContent: 'center',
    alignSelf: 'center',
  },
  text: {
    ...typography.h2,
    color: colors.surface,
    fontWeight: '700',
  },
});