//import { useState, useEffect } from "react";
//import {
//  Text,
//  Pressable,
//  Alert,
//  FlatList,
//  ActivityIndicator,
//  StyleSheet,
//} from "react-native";
//import AsyncStorage from "@react-native-async-storage/async-storage";
//import client from "../../api/client";
//
//import Screen from "../../components/Screen";
//import Header from "../../components/Header";
//import Card from "../../components/Card";
//import Button from "../../components/Button";
//import StatusBadge from "../../components/StatusBadge";
//import { colors, typography, spacing, radius } from "../../theme";
//
//export default function FacultyHomeScreen({ navigation }) {
//  const [courses, setCourses] = useState([]);
//  const [selectedCourse, setSelectedCourse] = useState(null);
//  const [activeSession, setActiveSession] = useState(null);
//  const [roster, setRoster] = useState(null); // full roster object from /roster/, includes counts
//  const [loading, setLoading] = useState(false);
//  const [loadingCourses, setLoadingCourses] = useState(true);
//  const [markingId, setMarkingId] = useState(null); // student_id currently being marked, for per-row loading state
//
//  useEffect(() => {
//    fetchCourses();
//  }, []);
//
//  const fetchCourses = async () => {
//    try {
//      const res = await client.get("/academics/my-courses/");
//      setCourses(res.data);
//    } catch (e) {
//      Alert.alert("Error", "Could not load courses");
//    }
//    setLoadingCourses(false);
//  };
//
//  const startSession = async () => {
//    if (!selectedCourse) {
//      Alert.alert("Select a course first");
//      return;
//    }
//    if (!selectedCourse.classroom_id) {
//      Alert.alert(
//        "No classroom set",
//        "This course has no timetable/classroom assigned yet.",
//      );
//      return;
//    }
//    setLoading(true);
//    try {
//      const res = await client.post("/attendance/sessions/start/", {
//        course: selectedCourse.id,
//        classroom: selectedCourse.classroom_id,
//      });
//      setActiveSession(res.data);
//    } catch (e) {
//      Alert.alert(
//        "Error",
//        JSON.stringify(e.response?.data) || "Could not start session",
//      );
//    }
//    setLoading(false);
//  };
//
//  const endSession = async () => {
//    if (!activeSession) return;
//    setLoading(true);
//    try {
//      await client.post(`/attendance/sessions/${activeSession.id}/end/`);
//      setActiveSession(null);
//      setRoster(null);
//      setSelectedCourse(null);
//    } catch (e) {
//      Alert.alert("Error", "Could not end session");
//    }
//    setLoading(false);
//  };
//
//  // Fetches the FULL roster (present + flagged + absent) in one call —
//  // this is what makes every enrolled student visible in one place,
//  // not just the ones who've marked so far.
//  const fetchRoster = async () => {
//    if (!activeSession) return;
//    try {
//      const res = await client.get(
//        `/attendance/sessions/${activeSession.id}/roster/`,
//      );
//      setRoster(res.data);
//    } catch (e) {
//      // silent fail on background poll
//    }
//  };
//
//  useEffect(() => {
//    if (!activeSession) return;
//    fetchRoster();
//    const interval = setInterval(fetchRoster, 4000);
//    return () => clearInterval(interval);
//  }, [activeSession]);
//
//  const handleLogout = async () => {
//    await AsyncStorage.clear();
//    navigation.replace("Login");
//  };
//
//  // Works for BOTH flagged students and absent students (no record at all) —
//  // the backend endpoint creates a record if one doesn't exist yet.
//  const handleMarkPresent = async (studentId) => {
//    setMarkingId(studentId);
//    try {
//      await client.post(
//        `/attendance/sessions/${activeSession.id}/mark-present/`,
//        { student_id: studentId },
//      );
//      fetchRoster();
//    } catch (e) {
//      Alert.alert(
//        "Error",
//        JSON.stringify(e.response?.data) || "Could not mark student present",
//      );
//    }
//    setMarkingId(null);
//  };
//
//  if (loadingCourses) {
//    return (
//      <Screen style={styles.centered}>
//        <ActivityIndicator size="large" color={colors.primary} />
//      </Screen>
//    );
//  }
//
//  // Course selection screen (before session starts)
//  if (!activeSession) {
//    return (
//      <Screen>
//        <Header title="Select a course" subtitle="Faculty" role="faculty" />
//
//        <FlatList
//          data={courses}
//          keyExtractor={(item) => item.id.toString()}
//          renderItem={({ item }) => {
//            const isSelected = selectedCourse?.id === item.id;
//            return (
//              <Pressable
//                onPress={() => setSelectedCourse(item)}
//                style={[
//                  styles.courseRow,
//                  isSelected && styles.courseRowSelected,
//                ]}
//              >
//                <Text
//                  style={[styles.courseCode, isSelected && styles.textSelected]}
//                >
//                  {item.code}
//                </Text>
//                <Text
//                  style={[
//                    styles.courseName,
//                    isSelected && styles.textSelectedMuted,
//                  ]}
//                >
//                  {item.name}
//                </Text>
//                <Text
//                  style={[
//                    styles.courseRoom,
//                    isSelected && styles.textSelectedMuted,
//                  ]}
//                >
//                  {item.classroom_name || "No room set"}
//                </Text>
//              </Pressable>
//            );
//          }}
//          ListEmptyComponent={
//            <Text style={styles.emptyText}>No courses assigned to you.</Text>
//          }
//        />
//
//        <Button
//          title={loading ? "Starting..." : "Start Session"}
//          onPress={startSession}
//          disabled={loading}
//          loading={loading}
//          style={styles.startBtn}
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
//  // Active session / roster screen
//  const rosterList = roster?.roster || [];
//
//  return (
//    <Screen>
//      <Header
//        title={`${selectedCourse?.code} — Live`}
//        subtitle="Faculty"
//        role="faculty"
//      />
//
//      {roster && (
//        <Card style={styles.summaryCard}>
//          <SummaryStat label="Present" count={roster.present_count} color={colors.present} />
//          <SummaryStat label="Flagged" count={roster.flagged_count} color={colors.flagged} />
//          <SummaryStat label="Absent" count={roster.absent_count} color={colors.absent} />
//          <SummaryStat label="Total" count={roster.total_enrolled} color={colors.textPrimary} />
//        </Card>
//      )}
//
//      <FlatList
//        data={rosterList}
//        keyExtractor={(item) => item.student_id.toString()}
//        style={styles.list}
//        renderItem={({ item }) => (
//          <Card style={styles.recordRow}>
//            <Text style={styles.studentName}>{item.student_name}</Text>
//            <Pressable style={styles.statusGroup}>
//              <StatusBadge status={item.status} />
//              {item.marked_manually && item.status === "PRESENT" && (
//                <Text style={styles.manualTag}>manual</Text>
//              )}
//              {(item.status === "FLAGGED" || item.status === "ABSENT") && (
//                <Button
//                  title={markingId === item.student_id ? "..." : "Mark Present"}
//                  onPress={() => handleMarkPresent(item.student_id)}
//                  disabled={markingId === item.student_id}
//                  variant="success"
//                  style={styles.markPresentBtn}
//                />
//              )}
//            </Pressable>
//          </Card>
//        )}
//        ListEmptyComponent={
//          <Text style={styles.emptyText}>No students enrolled in this course.</Text>
//        }
//      />
//
//      <Button
//        title="End Session"
//        onPress={endSession}
//        disabled={loading}
//        loading={loading}
//        variant="danger"
//        style={styles.endBtn}
//      />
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
//function SummaryStat({ label, count, color }) {
//  return (
//    <Text style={styles.summaryStat}>
//      <Text style={[styles.summaryCount, { color }]}>{count}</Text>
//      {"  "}
//      <Text style={styles.summaryLabel}>{label}</Text>
//    </Text>
//  );
//}
//
//const styles = StyleSheet.create({
//  centered: {
//    justifyContent: "center",
//    alignItems: "center",
//  },
//  list: {
//    marginTop: spacing.sm,
//  },
//  courseRow: {
//    padding: spacing.md,
//    borderRadius: radius.md,
//    backgroundColor: colors.surface,
//    borderWidth: 1,
//    borderColor: colors.border,
//    marginBottom: spacing.sm,
//  },
//  courseRowSelected: {
//    backgroundColor: colors.primary,
//    borderColor: colors.primary,
//  },
//  courseCode: {
//    ...typography.bodyBold,
//    color: colors.textPrimary,
//  },
//  courseName: {
//    ...typography.caption,
//    color: colors.textSecondary,
//  },
//  courseRoom: {
//    ...typography.caption,
//    color: colors.textDisabled,
//    marginTop: 2,
//  },
//  textSelected: { color: colors.surface },
//  textSelectedMuted: { color: colors.primaryLight },
//  startBtn: {
//    marginTop: spacing.md,
//  },
//  endBtn: {
//    marginTop: spacing.md,
//  },
//  logoutBtn: {
//    marginTop: spacing.md,
//  },
//  summaryCard: {
//    flexDirection: "row",
//    justifyContent: "space-around",
//    paddingVertical: spacing.md,
//  },
//  summaryStat: {
//    textAlign: "center",
//  },
//  summaryCount: {
//    ...typography.h3,
//    fontWeight: "700",
//  },
//  summaryLabel: {
//    ...typography.caption,
//    color: colors.textSecondary,
//  },
//  recordRow: {
//    flexDirection: "row",
//    justifyContent: "space-between",
//    alignItems: "center",
//  },
//  studentName: {
//    ...typography.body,
//    color: colors.textPrimary,
//    flex: 1,
//  },
//  statusGroup: {
//    flexDirection: "row",
//    alignItems: "center",
//    gap: spacing.sm,
//  },
//  manualTag: {
//    ...typography.caption,
//    color: colors.textSecondary,
//    fontStyle: "italic",
//  },
//  markPresentBtn: {
//    minHeight: 32,
//    paddingHorizontal: spacing.sm,
//  },
//  emptyText: {
//    ...typography.body,
//    color: colors.textSecondary,
//    textAlign: "center",
//    marginTop: spacing.lg,
//  },
//});

import { useState, useEffect, useMemo } from "react";
import {
  Text,
  View,
  Pressable,
  Alert,
  FlatList,
  ActivityIndicator,
  StyleSheet,
} from "react-native";
import * as Location from "expo-location";
import { Ionicons } from "@expo/vector-icons";
import AsyncStorage from "@react-native-async-storage/async-storage";
import client from "../../api/client";

import Screen from "../../components/Screen";
import Header from "../../components/Header";
import Card from "../../components/Card";
import Button from "../../components/Button";
import Input from "../../components/Input";
import StatusBadge from "../../components/StatusBadge";
import EmptyState from "../../components/EmptyState";
import { colors, typography, spacing, radius } from "../../theme";
import { getErrorMessage } from "../../utils/errorMessage";

export default function FacultyHomeScreen({ navigation }) {
  const [courses, setCourses] = useState([]);
  const [selectedCourse, setSelectedCourse] = useState(null);
  const [activeSession, setActiveSession] = useState(null);
  const [roster, setRoster] = useState(null);
  const [loading, setLoading] = useState(false);
  const [loadingCourses, setLoadingCourses] = useState(true);
  const [markingId, setMarkingId] = useState(null);
  const [searchQuery, setSearchQuery] = useState("");

  // STEP 15/§14: clearly visible Profile entry point.
  const profileButton = (
    <Pressable
      onPress={() => navigation.navigate("Profile")}
      hitSlop={{ top: 8, bottom: 8, left: 8, right: 8 }}
    >
      <Ionicons name="person-circle-outline" size={26} color={colors.textPrimary} />
    </Pressable>
  ); // STEP 14/§20

  useEffect(() => {
    init();
  }, []);

  const init = async () => {
    await Promise.all([fetchCourses(), checkForActiveSession()]);
    setLoadingCourses(false);
  };

  const fetchCourses = async () => {
    try {
      const res = await client.get("/academics/my-courses/");
      setCourses(res.data);
    } catch (e) {
      Alert.alert("Unable to Load Courses", getErrorMessage(e));
    }
  };

  const checkForActiveSession = async () => {
    try {
      const res = await client.get("/faculty/attendance/active/");
      setActiveSession({ id: res.data.id });
      setSelectedCourse({
        id: res.data.course_id,
        code: res.data.course_code,
        name: res.data.course_name,
      });
    } catch (e) {
      if (e.response?.status !== 404) {
        console.log(
          "ACTIVE SESSION CHECK ERROR:",
          JSON.stringify(e.response?.data),
          e.message,
        );
      }
    }
  };

  const startSession = async () => {
    if (!selectedCourse) {
      Alert.alert("Select a course first");
      return;
    }
    if (!selectedCourse.classroom_id) {
      Alert.alert(
        "No classroom set",
        "This course has no timetable/classroom assigned yet.",
      );
      return;
    }

    setLoading(true);
    try {
      const { status: permStatus } = await Location.requestForegroundPermissionsAsync();
      if (permStatus !== "granted") {
        Alert.alert(
          "Permission required",
          "Location permission is required to start attendance.",
        );
        return;
      }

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

      if (location.coords.accuracy && location.coords.accuracy > 100) {
        Alert.alert(
          "Location not accurate enough",
          "Your current location is not accurate enough. Please move to an open area and try again.",
        );
        return;
      }

      const roundedLat = parseFloat(location.coords.latitude.toFixed(6));
      const roundedLon = parseFloat(location.coords.longitude.toFixed(6));

      const res = await client.post("/attendance/sessions/start/", {
        course: selectedCourse.id,
        classroom: selectedCourse.classroom_id,
        latitude: roundedLat,
        longitude: roundedLon,
      });
      setActiveSession(res.data);
    } catch (e) {
      Alert.alert("Unable to Start Lecture", getErrorMessage(e));
    } finally {
      setLoading(false);
    }
  };

  // STEP 14/§24: confirmation dialog showing the current breakdown
  // before actually ending the lecture, instead of ending immediately.
  const handleEndSessionPress = () => {
    const p = roster?.present_count ?? 0;
    const f = roster?.flagged_count ?? 0;
    const a = roster?.absent_count ?? 0;
    Alert.alert(
      "End Lecture?",
      `Attendance marking will stop after this lecture is ended.\n\nPresent: ${p}\nFlagged: ${f}\nAbsent: ${a}`,
      [
        { text: "Cancel", style: "cancel" },
        { text: "End Lecture", style: "destructive", onPress: confirmEndSession },
      ],
    );
  };

  const confirmEndSession = async () => {
    if (!activeSession) return;
    setLoading(true);
    try {
      await client.post(`/attendance/sessions/${activeSession.id}/end/`);
      setActiveSession(null);
      setRoster(null);
      setSelectedCourse(null);
      setSearchQuery("");
      Alert.alert("Lecture Ended");
    } catch (e) {
      Alert.alert("Unable to End Lecture", getErrorMessage(e));
    } finally {
      setLoading(false);
    }
  };

  const fetchRoster = async () => {
    if (!activeSession) return;
    try {
      const res = await client.get(
        `/attendance/sessions/${activeSession.id}/roster/`,
      );
      setRoster(res.data);
    } catch (e) {
      // silent on background poll — next 4s retry covers a transient miss
    }
  };

  useEffect(() => {
    if (!activeSession) return;
    fetchRoster();
    const interval = setInterval(fetchRoster, 4000);
    return () => clearInterval(interval);
  }, [activeSession]);

  const handleLogout = async () => {
    await AsyncStorage.clear();
    navigation.replace("Login");
  };

  const handleMarkPresent = (studentId, studentName) => {
    Alert.alert(
      `Mark ${studentName} as present?`,
      "This attendance will be recorded manually by faculty.",
      [
        { text: "Cancel", style: "cancel" },
        { text: "Mark Present", onPress: () => confirmMarkPresent(studentId) },
      ],
    );
  };

  const confirmMarkPresent = async (studentId) => {
    setMarkingId(studentId);
    try {
      await client.post(
        `/attendance/sessions/${activeSession.id}/mark-present/`,
        { student_id: studentId },
      );
      fetchRoster();
      Alert.alert("Student marked present");
    } catch (e) {
      Alert.alert("Unable to Mark Present", getErrorMessage(e));
    } finally {
      setMarkingId(null);
    }
  };

  // STEP 14/§20: client-side search — no extra requests, filters the
  // roster already in memory by name.
  const rosterList = roster?.roster || [];
  const filteredRoster = useMemo(() => {
    if (!searchQuery.trim()) return rosterList;
    const q = searchQuery.trim().toLowerCase();
    return rosterList.filter((item) =>
      item.student_name?.toLowerCase().includes(q),
    );
  }, [rosterList, searchQuery]);

  if (loadingCourses) {
    return (
      <Screen style={styles.centered}>
        <ActivityIndicator size="large" color={colors.primary} />
        <Text style={styles.loadingText}>Loading dashboard...</Text>
      </Screen>
    );
  }

  if (!activeSession) {
    return (
      <Screen>
        <Header title="Select a course" subtitle="Faculty" role="faculty" right={profileButton} />

        <FlatList
          data={courses}
          keyExtractor={(item) => item.id.toString()}
          renderItem={({ item }) => {
            const isSelected = selectedCourse?.id === item.id;
            return (
              <Pressable
                onPress={() => setSelectedCourse(item)}
                style={[
                  styles.courseRow,
                  isSelected && styles.courseRowSelected,
                ]}
              >
                <Text style={[styles.courseCode, isSelected && styles.textSelected]}>
                  {item.code}
                </Text>
                <Text style={[styles.courseName, isSelected && styles.textSelectedMuted]}>
                  {item.name}
                </Text>
                <Text style={[styles.courseRoom, isSelected && styles.textSelectedMuted]}>
                  {item.classroom_name || "No room set"}
                </Text>
              </Pressable>
            );
          }}
          ListEmptyComponent={
            <EmptyState title="No Courses Found" message="You have no courses assigned yet." />
          }
        />

        <Button
          title={loading ? "Starting..." : "Start Lecture"}
          onPress={startSession}
          disabled={loading}
          loading={loading}
          style={styles.startBtn}
        />
        <Button title="Log out" onPress={handleLogout} variant="ghost" style={styles.logoutBtn} />
      </Screen>
    );
  }

  return (
    <Screen>
      <Header
        title={`${selectedCourse?.code} — Live`}
        subtitle="Faculty"
        role="faculty"
        right={profileButton}
      />

      {roster ? (
        <Card style={styles.summaryCard}>
          <SummaryStat label="Present" count={roster.present_count} color={colors.present} />
          <SummaryStat label="Flagged" count={roster.flagged_count} color={colors.flagged} />
          <SummaryStat label="Absent" count={roster.absent_count} color={colors.absent} />
          <SummaryStat label="Total" count={roster.total_enrolled} color={colors.textPrimary} />
        </Card>
      ) : (
        <Text style={styles.loadingRosterText}>Loading roster...</Text>
      )}

      {rosterList.length > 0 && (
        <Input
          placeholder="Search students..."
          value={searchQuery}
          onChangeText={setSearchQuery}
          autoCapitalize="none"
          style={styles.searchInput}
        />
      )}

      <FlatList
        data={filteredRoster}
        keyExtractor={(item) => item.student_id.toString()}
        style={styles.list}
        renderItem={({ item }) => (
          <Card style={styles.recordRow}>
            <View style={styles.studentInfo}>
              <Text style={styles.studentName}>{item.student_name}</Text>
              {item.distance_meters !== null && item.distance_meters !== undefined && (
                <Text style={styles.distanceText}>
                  GPS distance: {Math.round(item.distance_meters)}m
                </Text>
              )}
            </View>
            <Pressable style={styles.statusGroup}>
              <StatusBadge status={item.status} />
              {item.marked_manually && item.status === "PRESENT" && (
                <Text style={styles.manualTag}>manual</Text>
              )}
              {(item.status === "FLAGGED" || item.status === "ABSENT") && (
                <Button
                  title={markingId === item.student_id ? "..." : item.status === "FLAGGED" ? "Override" : "Mark Present"}
                  onPress={() => handleMarkPresent(item.student_id, item.student_name)}
                  disabled={markingId === item.student_id}
                  variant="success"
                  style={styles.markPresentBtn}
                />
              )}
            </Pressable>
          </Card>
        )}
        ListEmptyComponent={
          searchQuery ? (
            <EmptyState title="No Matches" message={`No students match "${searchQuery}".`} />
          ) : (
            <EmptyState title="No Students Enrolled" message="No students are enrolled in this course yet." />
          )
        }
      />

      <Button
        title="End Lecture"
        onPress={handleEndSessionPress}
        disabled={loading}
        loading={loading}
        variant="danger"
        style={styles.endBtn}
      />
      <Button title="Log out" onPress={handleLogout} variant="ghost" style={styles.logoutBtn} />
    </Screen>
  );
}

function SummaryStat({ label, count, color }) {
  return (
    <Text style={styles.summaryStat}>
      <Text style={[styles.summaryCount, { color }]}>{count}</Text>
      {"  "}
      <Text style={styles.summaryLabel}>{label}</Text>
    </Text>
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
  loadingRosterText: {
    ...typography.caption,
    color: colors.textSecondary,
    textAlign: "center",
    marginVertical: spacing.md,
  },
  list: {
    marginTop: spacing.sm,
  },
  searchInput: {
    marginTop: spacing.sm,
    marginBottom: 0,
  },
  courseRow: {
    padding: spacing.md,
    borderRadius: radius.md,
    backgroundColor: colors.surface,
    borderWidth: 1,
    borderColor: colors.border,
    marginBottom: spacing.sm,
  },
  courseRowSelected: {
    backgroundColor: colors.primary,
    borderColor: colors.primary,
  },
  courseCode: {
    ...typography.bodyBold,
    color: colors.textPrimary,
  },
  courseName: {
    ...typography.caption,
    color: colors.textSecondary,
  },
  courseRoom: {
    ...typography.caption,
    color: colors.textDisabled,
    marginTop: 2,
  },
  textSelected: { color: colors.surface },
  textSelectedMuted: { color: colors.primaryLight },
  startBtn: {
    marginTop: spacing.md,
  },
  endBtn: {
    marginTop: spacing.md,
  },
  logoutBtn: {
    marginTop: spacing.md,
  },
  summaryCard: {
    flexDirection: "row",
    justifyContent: "space-around",
    paddingVertical: spacing.md,
  },
  summaryStat: {
    textAlign: "center",
  },
  summaryCount: {
    ...typography.h3,
    fontWeight: "700",
  },
  summaryLabel: {
    ...typography.caption,
    color: colors.textSecondary,
  },
  recordRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
  },
  studentName: {
    ...typography.body,
    color: colors.textPrimary,
    flex: 1,
  },
  studentInfo: {
    flex: 1,
  },
  distanceText: {
    ...typography.caption,
    color: colors.textSecondary,
    marginTop: 2,
  },
  statusGroup: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.sm,
  },
  manualTag: {
    ...typography.caption,
    color: colors.textSecondary,
    fontStyle: "italic",
  },
  markPresentBtn: {
    minHeight: 32,
    paddingHorizontal: spacing.sm,
  },
});