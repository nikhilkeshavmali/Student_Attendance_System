//import { useState, useEffect } from "react";
//import { View, Text, Alert, ActivityIndicator, StyleSheet } from "react-native";
//import * as Location from "expo-location";
//import AsyncStorage from "@react-native-async-storage/async-storage";
//import client from "../../api/client";
//
//import Screen from "../../components/Screen";
//import Header from "../../components/Header";
//import Card from "../../components/Card";
//import Button from "../../components/Button";
//import { colors, typography, spacing } from "../../theme";
//
//export default function StudentHomeScreen({ navigation }) {
//  const [session, setSession] = useState(null);
//  const [loadingSession, setLoadingSession] = useState(true);
//  const [marking, setMarking] = useState(false);
//
//  useEffect(() => {
//    fetchActiveSession();
//  }, []);
//
//  const fetchActiveSession = async () => {
//    try {
//      const res = await client.get("/attendance/active-session/");
//      setSession(res.data);
//    } catch (e) {
//      setSession(null);
//    }
//    setLoadingSession(false);
//  };
//
//  const handleMarkAttendance = async () => {
//    setMarking(true);
//    try {
//      const { status } = await Location.requestForegroundPermissionsAsync();
//      if (status !== "granted") {
//        Alert.alert(
//          "Permission needed",
//          "Location access is required to mark attendance.",
//        );
//        setMarking(false);
//        return;
//      }
//
//      const location = await Location.getCurrentPositionAsync({
//        accuracy: Location.Accuracy.High,
//      });
//
//      const roundedLat = parseFloat(location.coords.latitude.toFixed(6));
//      const roundedLon = parseFloat(location.coords.longitude.toFixed(6));
//
//      const res = await client.post("/attendance/mark/", {
//        session_id: session.id,
//        latitude: roundedLat,
//        longitude: roundedLon,
//      });
//
//      Alert.alert("Marked", `Status: ${res.data.status}`);
//    } catch (e) {
//      Alert.alert(
//        "Error",
//        JSON.stringify(e.response?.data) ||
//          e.message ||
//          "Could not mark attendance",
//      );
//    }
//    setMarking(false);
//  };
//
//  const handleLogout = async () => {
//    await AsyncStorage.clear();
//    navigation.replace("Login");
//  };
//
//  if (loadingSession) {
//    return (
//      <Screen style={styles.centered}>
//        <ActivityIndicator size="large" color={colors.primary} />
//      </Screen>
//    );
//  }
//
//  if (!session) {
//    return (
//      <Screen style={styles.centered}>
//        <Header title="Attendance" subtitle="Student" role="student" />
//        <Text style={styles.info}>No active session right now.</Text>
//        <Button
//          title="Refresh"
//          onPress={fetchActiveSession}
//          variant="outline"
//          style={styles.refreshBtn}
//        />
//        <Button
//          title="Log out"
//          onPress={handleLogout}
//          variant="ghost"
//          style={styles.logoutBtn}
//        />
//      </Screen>
//    );
//  }
//
//  return (
//    <Screen style={styles.centered}>
//      <Header title="Attendance" subtitle="Student" role="student" />
//
//      <Card style={styles.sessionCard}>
//        <Text style={styles.courseText}>{session.course_name}</Text>
//        <Text style={styles.roomText}>Room {session.classroom_name}</Text>
//
//        <Button
//          title={marking ? "Marking..." : "Mark Attendance"}
//          onPress={handleMarkAttendance}
//          disabled={marking}
//          loading={marking}
//          style={styles.markBtn}
//        />
//
//        <Button
//          title="View attendance history"
//          onPress={() => navigation.navigate("AttendanceHistory")}
//          variant="ghost"
//          style={styles.historyBtn}
//        />
//      </Card>
//
//      <Button
//        title="Log out"
//        onPress={handleLogout}
//        variant="ghost"
//        style={styles.logoutBtn}
//      />
//    </Screen>
//  );
//}
//
//const styles = StyleSheet.create({
//  centered: {
//    justifyContent: "center",
//    alignItems: "stretch",
//  },
//  sessionCard: {
//    alignItems: "center",
//    paddingVertical: spacing.lg,
//  },
//  courseText: {
//    ...typography.h2,
//    color: colors.textPrimary,
//    marginBottom: spacing.xs / 2,
//  },
//  roomText: {
//    ...typography.body,
//    color: colors.textSecondary,
//    marginBottom: spacing.lg,
//  },
//  info: {
//    ...typography.body,
//    color: colors.textSecondary,
//    textAlign: "center",
//    marginBottom: spacing.md,
//  },
//  markBtn: {
//    width: "100%",
//    marginTop: spacing.sm,
//  },
//  historyBtn: {
//    marginTop: spacing.sm,
//  },
//  refreshBtn: {
//    marginTop: spacing.sm,
//  },
//  logoutBtn: {
//    marginTop: spacing.lg,
//  },
//});

import { useState, useEffect } from "react";
import { View, Text, Pressable, Alert, ActivityIndicator, StyleSheet } from "react-native";
import { Ionicons } from "@expo/vector-icons";
import * as Location from "expo-location";
import AsyncStorage from "@react-native-async-storage/async-storage";
import client from "../../api/client";

import Screen from "../../components/Screen";
import Header from "../../components/Header";
import Card from "../../components/Card";
import Button from "../../components/Button";
import EmptyState from "../../components/EmptyState";
import { colors, typography, spacing } from "../../theme";
import { getErrorMessage } from "../../utils/errorMessage";

export default function StudentHomeScreen({ navigation }) {
  const [session, setSession] = useState(null);
  const [loadingSession, setLoadingSession] = useState(true);
  const [marking, setMarking] = useState(false);

  // STEP 15/§14: clearly visible Profile entry point from the dashboard,
  // reused in the Header's right slot below (multiple render branches).
  const profileButton = (
    <Pressable
      onPress={() => navigation.navigate("Profile")}
      hitSlop={{ top: 8, bottom: 8, left: 8, right: 8 }}
    >
      <Ionicons name="person-circle-outline" size={26} color={colors.textPrimary} />
    </Pressable>
  );

  useEffect(() => {
    fetchActiveSession();
  }, []);

  const fetchActiveSession = async () => {
    try {
      const res = await client.get("/attendance/active-session/");
      setSession(res.data);
    } catch (e) {
      setSession(null);
    }
    setLoadingSession(false);
  };

  const handleMarkAttendance = async () => {
    setMarking(true);
    try {
      const { status } = await Location.requestForegroundPermissionsAsync();
      if (status !== "granted") {
        Alert.alert(
          "Permission needed",
          "Location permission is required to mark attendance.",
        );
        return;
      }

      // STEP 13: separate try/catch around the location fetch itself,
      // matching the pattern already used in FacultyHomeScreen — GPS
      // failures (disabled services, timeout, no fix) now get a specific,
      // actionable message instead of falling into the same generic
      // catch as an API error.
      let location;
      try {
        location = await Location.getCurrentPositionAsync({
          accuracy: Location.Accuracy.High,
        });
      } catch (e) {
        Alert.alert(
          "Location unavailable",
          "Please enable location services and try again.",
        );
        return;
      }

      // STEP 13/§8: accuracy check, matching the same 100m threshold
      // already used in FacultyHomeScreen for consistency.
      if (location.coords.accuracy && location.coords.accuracy > 100) {
        Alert.alert(
          "Location not accurate enough",
          "Your current location is not accurate enough. Please move to an open area and try again.",
        );
        return;
      }

      const roundedLat = parseFloat(location.coords.latitude.toFixed(6));
      const roundedLon = parseFloat(location.coords.longitude.toFixed(6));

      const res = await client.post("/attendance/mark/", {
        session_id: session.id,
        latitude: roundedLat,
        longitude: roundedLon,
      });

      // STEP 13/§20: show the distance alongside the status — the
      // backend already returns this, just wasn't being shown before.
      const distanceText =
        res.data.distance_meters !== undefined
          ? ` (${Math.round(res.data.distance_meters)}m from faculty)`
          : "";
      // STEP 14/§12: distinct, clear messaging per outcome instead of a
      // generic "Status: X" line — matches spec's PRESENT vs FLAGGED
      // wording exactly.
      if (res.data.status === "PRESENT") {
        Alert.alert("Attendance Marked Successfully", distanceText ? `You are inside the attendance area${distanceText}.` : undefined);
      } else {
        Alert.alert(
          "Attendance Submitted",
          `Your location is outside the allowed attendance area and has been flagged${distanceText}.`,
        );
      }
      fetchActiveSession();
    } catch (e) {
      Alert.alert("Unable to Mark Attendance", getErrorMessage(e));
    } finally {
      setMarking(false);
    }
  };

  const handleLogout = async () => {
    await AsyncStorage.clear();
    navigation.replace("Login");
  };

  if (loadingSession) {
    return (
      <Screen style={styles.centered}>
        <ActivityIndicator size="large" color={colors.primary} />
      </Screen>
    );
  }

  if (!session) {
    return (
      <Screen style={styles.centered}>
        <Header title="Attendance" subtitle="Student" role="student" right={profileButton} />
        <EmptyState
          title="No Active Lecture"
          message="There is currently no attendance session for your enrolled courses."
        />
        <Button
          title="Refresh"
          onPress={fetchActiveSession}
          variant="outline"
          style={styles.refreshBtn}
        />
        <Button
          title="Log out"
          onPress={handleLogout}
          variant="ghost"
          style={styles.logoutBtn}
        />
      </Screen>
    );
  }

  return (
    <Screen style={styles.centered}>
      <Header title="Attendance" subtitle="Student" role="student" right={profileButton} />

      <Card style={styles.sessionCard}>
        <Text style={styles.courseText}>{session.course_name}</Text>
        <Text style={styles.roomText}>Room {session.classroom_name}</Text>
        {session.faculty_name && (
          <Text style={styles.metaText}>Faculty: {session.faculty_name}</Text>
        )}
        {session.radius_meters !== undefined && (
          <Text style={styles.metaText}>
            Attendance radius: {session.radius_meters}m
          </Text>
        )}

        <Button
          title={marking ? "Marking..." : "Mark Attendance"}
          onPress={handleMarkAttendance}
          disabled={marking}
          loading={marking}
          style={styles.markBtn}
        />

        <Button
          title="View attendance history"
          onPress={() => navigation.navigate("AttendanceHistory")}
          variant="ghost"
          style={styles.historyBtn}
        />
      </Card>

      <Button
        title="Log out"
        onPress={handleLogout}
        variant="ghost"
        style={styles.logoutBtn}
      />
    </Screen>
  );
}

const styles = StyleSheet.create({
  centered: {
    justifyContent: "center",
    alignItems: "stretch",
  },
  sessionCard: {
    alignItems: "center",
    paddingVertical: spacing.lg,
  },
  courseText: {
    ...typography.h2,
    color: colors.textPrimary,
    marginBottom: spacing.xs / 2,
  },
  roomText: {
    ...typography.body,
    color: colors.textSecondary,
    marginBottom: spacing.xs / 2,
  },
  metaText: {
    ...typography.caption,
    color: colors.textSecondary,
    marginBottom: spacing.xs / 2,
  },
  info: {
    ...typography.body,
    color: colors.textSecondary,
    textAlign: "center",
    marginBottom: spacing.md,
  },
  markBtn: {
    width: "100%",
    marginTop: spacing.sm,
  },
  historyBtn: {
    marginTop: spacing.sm,
  },
  refreshBtn: {
    marginTop: spacing.sm,
  },
  logoutBtn: {
    marginTop: spacing.lg,
  },
});