// components/Button.js
// Usage:
//   <Button title="Mark Attendance" onPress={handleMark} />
//   <Button title="End Session" variant="danger" onPress={handleEnd} />
//   <Button title="Cancel" variant="outline" onPress={handleCancel} />
//   <Button title="Loading..." loading disabled />

import React from 'react';
import { Pressable, Text, StyleSheet, ActivityIndicator } from 'react-native';
import { colors, typography, spacing, radius } from '../theme';

const VARIANTS = {
  primary: { bg: colors.primary, text: colors.surface, border: colors.primary },
  danger: { bg: colors.error, text: colors.surface, border: colors.error },
  success: { bg: colors.present, text: colors.surface, border: colors.present },
  outline: { bg: 'transparent', text: colors.primary, border: colors.primary },
  ghost: { bg: 'transparent', text: colors.primary, border: 'transparent' },
};

export default function Button({
  title,
  onPress,
  variant = 'primary',
  disabled = false,
  loading = false,
  style,
}) {
  const v = VARIANTS[variant] || VARIANTS.primary;
  const isDisabled = disabled || loading;

  return (
    <Pressable
      onPress={onPress}
      disabled={isDisabled}
      style={({ pressed }) => [
        styles.base,
        {
          backgroundColor: v.bg,
          borderColor: v.border,
          opacity: isDisabled ? 0.5 : pressed ? 0.85 : 1,
        },
        style,
      ]}
    >
      {loading ? (
        <ActivityIndicator color={v.text} />
      ) : (
        <Text style={[styles.text, { color: v.text }]}>{title}</Text>
      )}
    </Pressable>
  );
}

const styles = StyleSheet.create({
  base: {
    minHeight: 48,
    borderRadius: radius.md,
    borderWidth: 1.5,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: spacing.lg,
  },
  text: {
    ...typography.button,
  },
});