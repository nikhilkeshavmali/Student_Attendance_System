// components/EmptyState.js
// STEP 14/§29: one consistent empty-state look instead of a bare line of
// text per screen. Usage:
//   <EmptyState title="No Active Lecture" message="There is currently no attendance session for your enrolled courses." />

import React from "react";
import { View, Text, StyleSheet } from "react-native";
import Button from "./Button";
import { colors, typography, spacing } from "../theme";

export default function EmptyState({ title, message, actionLabel, onAction }) {
  return (
    <View style={styles.container}>
      <Text style={styles.title}>{title}</Text>
      {message ? <Text style={styles.message}>{message}</Text> : null}
      {actionLabel && onAction ? (
        <Button
          title={actionLabel}
          onPress={onAction}
          variant="outline"
          style={styles.action}
        />
      ) : null}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    alignItems: "center",
    paddingVertical: spacing.xl,
    paddingHorizontal: spacing.lg,
  },
  title: {
    ...typography.h3,
    color: colors.textPrimary,
    textAlign: "center",
    marginBottom: spacing.xs,
  },
  message: {
    ...typography.body,
    color: colors.textSecondary,
    textAlign: "center",
  },
  action: {
    marginTop: spacing.md,
  },
});