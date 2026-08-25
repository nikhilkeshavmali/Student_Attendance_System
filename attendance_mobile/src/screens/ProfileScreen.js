// screens/ProfileScreen.js
//
// STEP 15: one shared Profile screen for both Student and Faculty,
// branching only on role — per §3's "do not duplicate the entire
// profile implementation" instruction.
//
// IMPORTANT — fields actually confirmed to exist vs assumed:
// first_name/last_name (via get_full_name()), username, and role are
// CONFIRMED to work — they're used successfully throughout the rest of
// this app's backend. email, student ID, and any "account status" field
// are NOT confirmed, since the real accounts app has never been shared.
// This screen defensively hides anything not actually present in the
// API response rather than showing "undefined" — see §17/§18/§19.

// screens/ProfileScreen.js
//
// STEP 15: one shared Profile screen for both Student and Faculty,
// branching only on role — per §3's "do not duplicate the entire
// profile implementation" instruction.
//
// IMPORTANT — fields actually confirmed to exist vs assumed:
// first_name/last_name (via get_full_name()), username, and role are
// CONFIRMED to work — they're used successfully throughout the rest of
// this app's backend. email, student ID, and any "account status" field
// are NOT confirmed, since the real accounts app has never been shared.
// This screen defensively hides anything not actually present in the
// API response rather than showing "undefined" — see §17/§18/§19.

import { useState, useEffect, useCallback } from "react";
import { View, Text, ScrollView, Alert, ActivityIndicator, StyleSheet } from "react-native";
import AsyncStorage from "@react-native-async-storage/async-storage";
import client from "../api/client";

import Screen from "../components/Screen";
import Header from "../components/Header";
import Card from "../components/Card";
import Button from "../components/Button";
import AvatarInitials from "../components/AvatarInitials";
import EmptyState from "../components/EmptyState";
import { colors, typography, spacing } from "../theme";
import { getErrorMessage } from "../utils/errorMessage";

export default function ProfileScreen({ navigation }) {
  const [user, setUser] = useState(null);
  const [courses, setCourses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchProfile();
  }, []);

  const fetchProfile = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      // §6/§30: /accounts/me/ is the single source of truth here, called
      // once on mount — not on every render, not repeatedly.
      const meRes = await client.get("/accounts/me/");
      setUser(meRes.data);

      // §19/§20: academic info comes from EXISTING endpoints, not a new
      // profile-specific API. Role-appropriate endpoint chosen below.
      try {
        if (meRes.data.role === "STUDENT") {
          const coursesRes = await client.get("/student/courses/");
          setCourses(coursesRes.data || []);
        } else if (meRes.data.role === "FACULTY") {
          const coursesRes = await client.get("/academics/my-courses/");
          setCourses(coursesRes.data || []);
        }
      } catch (courseErr) {
        // Non-fatal — profile itself still loaded fine. Just show no
        // course list rather than failing the whole screen over it.
        console.log("PROFILE COURSES FETCH ERROR:", courseErr.message);
      }
    } catch (e) {
      if (e.response?.status === 401) {
        // §11: existing architecture's expired/invalid token handling —
        // not inventing a new refresh system here, just following what
        // every other screen in this app already does on auth failure.
        Alert.alert("Session expired", "Please login again.", [
          {
            text: "OK",
            onPress: async () => {
              await AsyncStorage.clear();
              navigation.replace("Login");
            },
          },
        ]);
      } else {
        setError(getErrorMessage(e));
      }
    } finally {
      setLoading(false);
    }
  }, [navigation]);

  const handleLogout = () => {
    Alert.alert("Logout", "Are you sure you want to logout?", [
      { text: "Cancel", style: "cancel" },
      {
        text: "Logout",
        style: "destructive",
        onPress: async () => {
          await AsyncStorage.clear();
          navigation.reset({ index: 0, routes: [{ name: "Login" }] });
        },
      },
    ]);
  };

  if (loading) {
    return (
      <Screen style={styles.centered}>
        <ActivityIndicator size="large" color={colors.primary} />
        <Text style={styles.loadingText}>Loading profile...</Text>
      </Screen>
    );
  }

  if (error) {
    return (
      <Screen style={styles.centered}>
        <EmptyState title="Unable to Load Profile" message={error} />
        <Button title="Retry" onPress={fetchProfile} variant="outline" style={styles.retryBtn} />
      </Screen>
    );
  }

  // §17: preferred name order — first+last, then username, never blank/undefined.
  const fullName =
    [user.first_name, user.last_name].filter(Boolean).join(" ").trim() || user.username;
  const roleLower = (user.role || "").toLowerCase();
  const roleLabel = user.role === "STUDENT" ? "Student" : user.role === "FACULTY" ? "Faculty" : user.role;

  return (
    <Screen scroll>
      <Header title="Profile" subtitle={roleLabel} role={roleLower} />

      <View style={styles.avatarBlock}>
        <AvatarInitials name={fullName} role={roleLower} />
        <Text style={styles.name}>{fullName}</Text>
        <Text style={styles.usernameSub}>@{user.username}</Text>
      </View>

      <SectionTitle>Personal Information</SectionTitle>
      <Card>
        <InfoRow label="Full Name" value={fullName} />
        {/* user.id is standard on every DRF user serializer — shown as a
            stable account identifier. Falls back to nothing displayed if
            somehow absent, never shows "undefined". */}
        {user.id !== undefined ? (
          <InfoRow label={user.role === "STUDENT" ? "Student ID" : "User ID"} value={String(user.id)} />
        ) : null}
        <InfoRow label="Username" value={user.username} />
        <InfoRow label="Email" value={user.email || "Not provided"} last />
      </Card>

      {courses.length > 0 && (
        <>
          <SectionTitle>
            {user.role === "STUDENT" ? "Enrolled Courses" : "Assigned Courses"}
          </SectionTitle>
          <Card>
            {courses.map((c, i) => (
              <InfoRow
                key={c.id ?? i}
                label={c.code || c.name}
                value={c.name && c.code ? c.name : c.department_name || ""}
                last={i === courses.length - 1}
              />
            ))}
          </Card>
        </>
      )}

      <SectionTitle>Account</SectionTitle>
      <Card>
        <InfoRow label="Role" value={roleLabel} last={user.is_active === undefined} />
        {/* Only shown if the API actually provides this field — not invented */}
        {user.is_active !== undefined ? (
          <InfoRow label="Account Status" value={user.is_active ? "Active" : "Inactive"} last />
        ) : null}
      </Card>

      <Button title="Logout" onPress={handleLogout} variant="danger" style={styles.logoutBtn} />
    </Screen>
  );
}

function SectionTitle({ children }) {
  return <Text style={styles.sectionTitle}>{children}</Text>;
}

function InfoRow({ label, value, last }) {
  return (
    <View style={[styles.infoRow, !last && styles.infoRowBorder]}>
      <Text style={styles.infoLabel}>{label}</Text>
      <Text style={styles.infoValue}>{value}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  centered: {
    justifyContent: "center",
    alignItems: "center",
  },
  loadingText: {
    ...typography.caption,
    color: colors.textSecondary,
    marginTop: spacing.sm,
  },
  retryBtn: {
    marginTop: spacing.md,
  },
  avatarBlock: {
    alignItems: "center",
    marginVertical: spacing.lg,
  },
  name: {
    ...typography.h2,
    color: colors.textPrimary,
    marginTop: spacing.sm,
  },
  usernameSub: {
    ...typography.caption,
    color: colors.textSecondary,
    marginTop: 2,
  },
  sectionTitle: {
    ...typography.label,
    color: colors.textSecondary,
    marginTop: spacing.md,
    marginBottom: spacing.sm,
  },
  infoRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    paddingVertical: spacing.sm,
  },
  infoRowBorder: {
    borderBottomWidth: 1,
    borderBottomColor: colors.border,
  },
  infoLabel: {
    ...typography.body,
    color: colors.textSecondary,
  },
  infoValue: {
    ...typography.bodyBold,
    color: colors.textPrimary,
    flexShrink: 1,
    textAlign: "right",
    marginLeft: spacing.md,
  },
  logoutBtn: {
    marginTop: spacing.lg,
    marginBottom: spacing.xl,
  },
});