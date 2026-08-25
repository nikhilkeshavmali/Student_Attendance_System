//import { useState, useEffect } from "react";
//import { View, Text, FlatList, ActivityIndicator, StyleSheet } from "react-native";
//import client from "../../api/client";
//
//import Screen from "../../components/Screen";
//import Header from "../../components/Header";
//import Card from "../../components/Card";
//import StatusBadge from "../../components/StatusBadge";
//import { colors, typography, spacing } from "../../theme";
//
//export default function AttendanceHistoryScreen() {
//  const [records, setRecords] = useState([]);
//  const [loading, setLoading] = useState(true);
//
//  useEffect(() => {
//    fetchHistory();
//  }, []);
//
//  const fetchHistory = async () => {
//    try {
//      const res = await client.get("/attendance/my-history/");
//      // The backend now paginates this endpoint —
//      // {count, next, previous, results: [...]} — instead of returning
//      // a plain array. Pull records out of `results`.
//      setRecords(res.data.results || []);
//    } catch (e) {
//      // silent fail
//    }
//    setLoading(false);
//  };
//
//  // Defensive: guarantees `records` is always an array by the time we
//  // compute stats or render the list, no matter what the API actually
//  // returned. Prevents this exact class of crash (a non-array value
//  // reaching .filter/.length) from happening again for any reason.
//  const safeRecords = Array.isArray(records) ? records : [];
//  const total = safeRecords.length;
//  const present = safeRecords.filter((r) => r.status === "PRESENT").length;
//  const percentage = total > 0 ? Math.round((present / total) * 100) : 0;
//
//  if (loading) {
//    return (
//      <Screen style={styles.centered}>
//        <ActivityIndicator size="large" color={colors.primary} />
//      </Screen>
//    );
//  }
//
//  return (
//    <Screen>
//      <Header title="Attendance History" subtitle="Student" role="student" />
//
//      <Card style={styles.summaryCard}>
//        <Text style={styles.percentage}>{percentage}%</Text>
//        <Text style={styles.summarySub}>
//          {present} of {total} sessions present
//        </Text>
//      </Card>
//
//      <FlatList
//        data={safeRecords}
//        keyExtractor={(item) => item.id.toString()}
//        renderItem={({ item }) => (
//          <Card style={styles.row} noPadding={false}>
//            <Text style={styles.rowDate}>
//              {new Date(item.timestamp).toLocaleString()}
//            </Text>
//            <StatusBadge status={item.status} />
//          </Card>
//        )}
//        ListEmptyComponent={
//          <Text style={styles.emptyText}>No attendance records yet.</Text>
//        }
//      />
//    </Screen>
//  );
//}
//
//const styles = StyleSheet.create({
//  centered: {
//    justifyContent: "center",
//    alignItems: "center",
//  },
//  summaryCard: {
//    alignItems: "center",
//    paddingVertical: spacing.lg,
//  },
//  percentage: {
//    ...typography.h1,
//    fontSize: 40,
//    color: colors.textPrimary,
//  },
//  summarySub: {
//    ...typography.caption,
//    color: colors.textSecondary,
//    marginTop: spacing.xs,
//  },
//  row: {
//    flexDirection: "row",
//    justifyContent: "space-between",
//    alignItems: "center",
//  },
//  rowDate: {
//    ...typography.body,
//    color: colors.textPrimary,
//  },
//  emptyText: {
//    ...typography.body,
//    color: colors.textSecondary,
//    textAlign: "center",
//    marginTop: spacing.lg,
//  },
//});

import { useState, useEffect } from "react";
import { View, Text, FlatList, ActivityIndicator, StyleSheet } from "react-native";
import client from "../../api/client";

import Screen from "../../components/Screen";
import Header from "../../components/Header";
import Card from "../../components/Card";
import StatusBadge from "../../components/StatusBadge";
import EmptyState from "../../components/EmptyState";
import Button from "../../components/Button";
import { colors, typography, spacing } from "../../theme";
import { getErrorMessage } from "../../utils/errorMessage";

export default function AttendanceHistoryScreen() {
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  // STEP 14/§30: previously a fetch failure and "genuinely no records
  // yet" looked identical (both showed an empty list). Now distinguished
  // so a real error doesn't masquerade as "you have no attendance."
  const [fetchError, setFetchError] = useState(null);

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    setLoading(true);
    setFetchError(null);
    try {
      const res = await client.get("/attendance/my-history/");
      // Paginated — {count, next, previous, results: [...]}.
      setRecords(res.data.results || []);
    } catch (e) {
      setFetchError(getErrorMessage(e));
    }
    setLoading(false);
  };

  // Defensive: guarantees `records` is always an array by the time we
  // compute stats or render the list, no matter what the API actually
  // returned.
  const safeRecords = Array.isArray(records) ? records : [];
  const total = safeRecords.length;
  const present = safeRecords.filter((r) => r.status === "PRESENT").length;
  const percentage = total > 0 ? Math.round((present / total) * 100) : 0;

  if (loading) {
    return (
      <Screen style={styles.centered}>
        <ActivityIndicator size="large" color={colors.primary} />
        <Text style={styles.loadingText}>Loading attendance...</Text>
      </Screen>
    );
  }

  if (fetchError) {
    return (
      <Screen style={styles.centered}>
        <Header title="Attendance History" subtitle="Student" role="student" />
        <EmptyState title="Something Went Wrong" message={fetchError} />
        <Button title="Retry" onPress={fetchHistory} variant="outline" style={styles.retryBtn} />
      </Screen>
    );
  }

  return (
    <Screen>
      <Header title="Attendance History" subtitle="Student" role="student" />

      <Card style={styles.summaryCard}>
        <Text style={styles.percentage}>{percentage}%</Text>
        <Text style={styles.summarySub}>
          {present} of {total} sessions present
        </Text>
      </Card>

      <FlatList
        data={safeRecords}
        keyExtractor={(item) => item.id.toString()}
        renderItem={({ item }) => (
          <Card style={styles.row} noPadding={false}>
            <View style={styles.rowInfo}>
              {item.course_name && (
                <Text style={styles.rowCourse}>{item.course_name}</Text>
              )}
              <Text style={styles.rowDate}>
                {new Date(item.timestamp).toLocaleString()}
              </Text>
            </View>
            <StatusBadge status={item.status} />
          </Card>
        )}
        ListEmptyComponent={
          <EmptyState
            title="No Attendance History"
            message="Your attendance records will appear here."
          />
        }
      />
    </Screen>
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
  summaryCard: {
    alignItems: "center",
    paddingVertical: spacing.lg,
  },
  percentage: {
    ...typography.h1,
    fontSize: 40,
    color: colors.textPrimary,
  },
  summarySub: {
    ...typography.caption,
    color: colors.textSecondary,
    marginTop: spacing.xs,
  },
  row: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
  },
  rowInfo: {
    flex: 1,
  },
  rowCourse: {
    ...typography.bodyBold,
    color: colors.textPrimary,
  },
  rowDate: {
    ...typography.caption,
    color: colors.textSecondary,
    marginTop: 2,
  },
});