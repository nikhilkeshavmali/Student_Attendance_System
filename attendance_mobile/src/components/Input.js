//// components/Input.js
//// Usage:
////   <Input label="Username" value={username} onChangeText={setUsername} />
////   <Input label="Password" secureTextEntry value={pw} onChangeText={setPw} error={pwError} />
//
//import React, { useState } from 'react';
//import { View, Text, TextInput, StyleSheet } from 'react-native';
//import { colors, typography, spacing, radius } from '../theme';
//
//export default function Input({ label, error, style, ...textInputProps }) {
//  const [focused, setFocused] = useState(false);
//
//  return (
//    <View style={[styles.wrapper, style]}>
//      {label ? <Text style={styles.label}>{label}</Text> : null}
//      <TextInput
//        style={[
//          styles.input,
//          focused && styles.inputFocused,
//          error && styles.inputError,
//        ]}
//        placeholderTextColor={colors.textDisabled}
//        onFocus={(e) => {
//          setFocused(true);
//          textInputProps.onFocus?.(e);
//        }}
//        onBlur={(e) => {
//          setFocused(false);
//          textInputProps.onBlur?.(e);
//        }}
//        {...textInputProps}
//      />
//      {error ? <Text style={styles.errorText}>{error}</Text> : null}
//    </View>
//  );
//}
//
//const styles = StyleSheet.create({
//  wrapper: {
//    marginBottom: spacing.md,
//  },
//  label: {
//    ...typography.label,
//    color: colors.textSecondary,
//    marginBottom: spacing.xs,
//  },
//  input: {
//    ...typography.body,
//    color: colors.textPrimary,
//    backgroundColor: colors.surface,
//    borderWidth: 1.5,
//    borderColor: colors.border,
//    borderRadius: radius.md,
//    paddingHorizontal: spacing.md,
//    paddingVertical: spacing.sm + 4,
//  },
//  inputFocused: {
//    borderColor: colors.primary,
//  },
//  inputError: {
//    borderColor: colors.error,
//  },
//  errorText: {
//    ...typography.caption,
//    color: colors.error,
//    marginTop: spacing.xs,
//  },
//});

// components/Input.js
// Usage:
//   <Input label="Username" value={username} onChangeText={setUsername} />
//   <Input label="Password" secureTextEntry value={pw} onChangeText={setPw} error={pwError} />
//
// STEP 14/§8: when secureTextEntry is passed, a show/hide eye toggle is
// added automatically — no new prop needed, existing <Input secureTextEntry />
// usages (e.g. LoginScreen's password field) get this for free.

import React, { useState } from 'react';
import { View, Text, TextInput, Pressable, StyleSheet } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { colors, typography, spacing, radius } from '../theme';

export default function Input({ label, error, style, secureTextEntry, ...textInputProps }) {
  const [focused, setFocused] = useState(false);
  const [visible, setVisible] = useState(false);
  const isPasswordField = !!secureTextEntry;

  return (
    <View style={[styles.wrapper, style]}>
      {label ? <Text style={styles.label}>{label}</Text> : null}
      <View style={styles.inputRow}>
        <TextInput
          style={[
            styles.input,
            isPasswordField && styles.inputWithIcon,
            focused && styles.inputFocused,
            error && styles.inputError,
          ]}
          placeholderTextColor={colors.textDisabled}
          secureTextEntry={isPasswordField ? !visible : false}
          onFocus={(e) => {
            setFocused(true);
            textInputProps.onFocus?.(e);
          }}
          onBlur={(e) => {
            setFocused(false);
            textInputProps.onBlur?.(e);
          }}
          {...textInputProps}
        />
        {isPasswordField && (
          <Pressable
            onPress={() => setVisible((v) => !v)}
            style={styles.eyeButton}
            hitSlop={{ top: 8, bottom: 8, left: 8, right: 8 }}
          >
            <Ionicons
              name={visible ? 'eye-off' : 'eye'}
              size={20}
              color={colors.textSecondary}
            />
          </Pressable>
        )}
      </View>
      {error ? <Text style={styles.errorText}>{error}</Text> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  wrapper: {
    marginBottom: spacing.md,
  },
  label: {
    ...typography.label,
    color: colors.textSecondary,
    marginBottom: spacing.xs,
  },
  inputRow: {
    position: 'relative',
    justifyContent: 'center',
  },
  input: {
    ...typography.body,
    color: colors.textPrimary,
    backgroundColor: colors.surface,
    borderWidth: 1.5,
    borderColor: colors.border,
    borderRadius: radius.md,
    paddingHorizontal: spacing.md,
    paddingVertical: spacing.sm + 4,
  },
  inputWithIcon: {
    paddingRight: spacing.xl + spacing.sm,
  },
  inputFocused: {
    borderColor: colors.primary,
  },
  inputError: {
    borderColor: colors.error,
  },
  eyeButton: {
    position: 'absolute',
    right: spacing.md,
  },
  errorText: {
    ...typography.caption,
    color: colors.error,
    marginTop: spacing.xs,
  },
});