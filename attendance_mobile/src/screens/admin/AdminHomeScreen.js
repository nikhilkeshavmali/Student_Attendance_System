//import { useState, useEffect } from "react";
//import {
//  View,
//  Text,
//  Pressable,
//  FlatList,
//  Alert,
//  StyleSheet,
//  ActivityIndicator,
//} from "react-native";
//import AsyncStorage from "@react-native-async-storage/async-storage";
//import client from "../../api/client";
//
//import Screen from "../../components/Screen";
//import Header from "../../components/Header";
//import Card from "../../components/Card";
//import Input from "../../components/Input";
//import Button from "../../components/Button";
//import { colors, typography, spacing, radius } from "../../theme";
//
//const TABS = ["Departments", "Classrooms", "Courses", "Timetable", "Enrollments"];
//
//export default function AdminHomeScreen({ navigation }) {
//  const [activeTab, setActiveTab] = useState("Departments");
//
//  const handleLogout = async () => {
//    await AsyncStorage.clear();
//    navigation.replace("Login");
//  };
//
//  return (
//    <Screen>
//      <Header title="Admin Dashboard" subtitle="Admin" role="admin" />
//
//      <View style={styles.tabRow}>
//        {TABS.map((tab) => (
//          <Pressable
//            key={tab}
//            onPress={() => setActiveTab(tab)}
//            style={[styles.tab, activeTab === tab && styles.tabActive]}
//          >
//            <Text
//              style={[
//                styles.tabText,
//                activeTab === tab && styles.tabTextActive,
//              ]}
//            >
//              {tab}
//            </Text>
//          </Pressable>
//        ))}
//      </View>
//
//      {activeTab === "Departments" && <DepartmentsTab />}
//      {activeTab === "Classrooms" && <ClassroomsTab />}
//      {activeTab === "Courses" && <CoursesTab />}
//      {activeTab === "Timetable" && <TimetableTab />}
//      {activeTab === "Enrollments" && <EnrollmentsTab />}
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
//// ---------------------------------------------------------------------------
//// Departments tab
//// ---------------------------------------------------------------------------
//function DepartmentsTab() {
//  const [items, setItems] = useState([]);
//  const [loading, setLoading] = useState(true);
//  const [name, setName] = useState("");
//  const [code, setCode] = useState("");
//
//  const fetchItems = async () => {
//    try {
//      const res = await client.get("/academics/departments/");
//      setItems(res.data);
//    } catch (e) {
//      Alert.alert("Error", "Could not load departments");
//    }
//    setLoading(false);
//  };
//
//  useEffect(() => {
//    fetchItems();
//  }, []);
//
//  const handleAdd = async () => {
//    if (!name || !code) {
//      Alert.alert("Missing fields", "Name and code are required.");
//      return;
//    }
//    try {
//      await client.post("/academics/departments/", { name, code });
//      setName("");
//      setCode("");
//      fetchItems();
//    } catch (e) {
//      Alert.alert(
//        "Error",
//        JSON.stringify(e.response?.data) || "Could not add department",
//      );
//    }
//  };
//
//  if (loading) return <ActivityIndicator style={styles.tabLoading} color={colors.primary} />;
//
//  return (
//    <View style={styles.tabContainer}>
//      <Text style={styles.sectionTitle}>Add Department</Text>
//      <Input placeholder="Department name" value={name} onChangeText={setName} />
//      <Input placeholder="Code (e.g. CS)" value={code} onChangeText={setCode} />
//      <Button title="Add Department" onPress={handleAdd} style={styles.addBtn} />
//
//      <Text style={styles.sectionTitle}>Existing Departments</Text>
//      <FlatList
//        data={items}
//        keyExtractor={(item) => item.id.toString()}
//        renderItem={({ item }) => (
//          <Card style={styles.listRow}>
//            <Text style={styles.listRowTitle}>
//              #{item.id} — {item.name} ({item.code})
//            </Text>
//          </Card>
//        )}
//        ListEmptyComponent={
//          <Text style={styles.emptyText}>No departments yet.</Text>
//        }
//      />
//    </View>
//  );
//}
//
//// ---------------------------------------------------------------------------
//// Classrooms tab
//// ---------------------------------------------------------------------------
//function ClassroomsTab() {
//  const [items, setItems] = useState([]);
//  const [loading, setLoading] = useState(true);
//  const [name, setName] = useState("");
//  const [lat, setLat] = useState("");
//  const [lng, setLng] = useState("");
//  const [radius, setRadius] = useState("50");
//
//  const fetchItems = async () => {
//    try {
//      const res = await client.get("/academics/classrooms/");
//      setItems(res.data);
//    } catch (e) {
//      Alert.alert("Error", "Could not load classrooms");
//    }
//    setLoading(false);
//  };
//
//  useEffect(() => {
//    fetchItems();
//  }, []);
//
//  const handleAdd = async () => {
//    if (!name || !lat || !lng) {
//      Alert.alert(
//        "Missing fields",
//        "Name, latitude, and longitude are required.",
//      );
//      return;
//    }
//    try {
//      await client.post("/academics/classrooms/", {
//        name,
//        latitude: parseFloat(lat).toFixed(6),
//        longitude: parseFloat(lng).toFixed(6),
//        radius_meters: parseInt(radius) || 50,
//      });
//      setName("");
//      setLat("");
//      setLng("");
//      setRadius("50");
//      fetchItems();
//    } catch (e) {
//      Alert.alert(
//        "Error",
//        JSON.stringify(e.response?.data) || "Could not add classroom",
//      );
//    }
//  };
//
//  if (loading) return <ActivityIndicator style={styles.tabLoading} color={colors.primary} />;
//
//  return (
//    <View style={styles.tabContainer}>
//      <Text style={styles.sectionTitle}>Add Classroom</Text>
//      <Input placeholder="Room name" value={name} onChangeText={setName} />
//      <Input
//        placeholder="Latitude"
//        value={lat}
//        onChangeText={setLat}
//        keyboardType="numeric"
//      />
//      <Input
//        placeholder="Longitude"
//        value={lng}
//        onChangeText={setLng}
//        keyboardType="numeric"
//      />
//      <Input
//        placeholder="Radius (meters)"
//        value={radius}
//        onChangeText={setRadius}
//        keyboardType="numeric"
//      />
//      <Button title="Add Classroom" onPress={handleAdd} style={styles.addBtn} />
//
//      <Text style={styles.sectionTitle}>Existing Classrooms</Text>
//      <FlatList
//        data={items}
//        keyExtractor={(item) => item.id.toString()}
//        renderItem={({ item }) => (
//          <Card style={styles.listRow}>
//            <Text style={styles.listRowTitle}>{item.name}</Text>
//            <Text style={styles.listRowSub}>
//              {item.latitude}, {item.longitude} · {item.radius_meters}m radius
//            </Text>
//          </Card>
//        )}
//        ListEmptyComponent={
//          <Text style={styles.emptyText}>No classrooms yet.</Text>
//        }
//      />
//    </View>
//  );
//}
//
//// ---------------------------------------------------------------------------
//// Courses tab
//// ---------------------------------------------------------------------------
//function CoursesTab() {
//  const [items, setItems] = useState([]);
//  const [departments, setDepartments] = useState([]);
//  const [loading, setLoading] = useState(true);
//  const [name, setName] = useState("");
//  const [code, setCode] = useState("");
//  const [departmentId, setDepartmentId] = useState("");
//  const [facultyId, setFacultyId] = useState("");
//
//  const fetchAll = async () => {
//    try {
//      const [coursesRes, deptRes] = await Promise.all([
//        client.get("/academics/courses/"),
//        client.get("/academics/departments/"),
//      ]);
//      setItems(coursesRes.data);
//      setDepartments(deptRes.data);
//    } catch (e) {
//      Alert.alert("Error", "Could not load courses");
//    }
//    setLoading(false);
//  };
//
//  useEffect(() => {
//    fetchAll();
//  }, []);
//
//  const handleAdd = async () => {
//    if (!name || !code || !departmentId) {
//      Alert.alert(
//        "Missing fields",
//        "Name, code, and department ID are required.",
//      );
//      return;
//    }
//    try {
//      await client.post("/academics/courses/", {
//        name,
//        code,
//        department: parseInt(departmentId),
//        faculty: facultyId ? parseInt(facultyId) : null,
//      });
//      setName("");
//      setCode("");
//      setDepartmentId("");
//      setFacultyId("");
//      fetchAll();
//    } catch (e) {
//      Alert.alert(
//        "Error",
//        JSON.stringify(e.response?.data) || "Could not add course",
//      );
//    }
//  };
//
//  if (loading) return <ActivityIndicator style={styles.tabLoading} color={colors.primary} />;
//
//  return (
//    <View style={styles.tabContainer}>
//      <Text style={styles.sectionTitle}>Add Course</Text>
//      <Input placeholder="Course name" value={name} onChangeText={setName} />
//      <Input
//        placeholder="Course code (e.g. CS301)"
//        value={code}
//        onChangeText={setCode}
//      />
//      <Input
//        placeholder="Department ID (see list below)"
//        value={departmentId}
//        onChangeText={setDepartmentId}
//        keyboardType="numeric"
//      />
//      <Input
//        placeholder="Faculty user ID (optional — see Django admin for user IDs)"
//        value={facultyId}
//        onChangeText={setFacultyId}
//        keyboardType="numeric"
//      />
//      <Button title="Add Course" onPress={handleAdd} style={styles.addBtn} />
//
//      <Text style={styles.sectionTitle}>Departments (for reference)</Text>
//      {departments.map((d) => (
//        <Text key={d.id} style={styles.hint}>
//          #{d.id} — {d.name} ({d.code})
//        </Text>
//      ))}
//
//      <Text style={styles.sectionTitle}>Existing Courses</Text>
//      <FlatList
//        data={items}
//        keyExtractor={(item) => item.id.toString()}
//        renderItem={({ item }) => (
//          <Card style={styles.listRow}>
//            <Text style={styles.listRowTitle}>
//              {item.code} — {item.name}
//            </Text>
//            <Text style={styles.listRowSub}>
//              {item.department_name} · Faculty:{" "}
//              {item.faculty_name || "unassigned"}
//            </Text>
//          </Card>
//        )}
//        ListEmptyComponent={<Text style={styles.emptyText}>No courses yet.</Text>}
//      />
//    </View>
//  );
//}
//
//// ---------------------------------------------------------------------------
//// Timetable tab
//// ---------------------------------------------------------------------------
//function TimetableTab() {
//  const [items, setItems] = useState([]);
//  const [courses, setCourses] = useState([]);
//  const [classrooms, setClassrooms] = useState([]);
//  const [loading, setLoading] = useState(true);
//  const [courseId, setCourseId] = useState("");
//  const [classroomId, setClassroomId] = useState("");
//  const [day, setDay] = useState("MON");
//  const [startTime, setStartTime] = useState("10:00");
//  const [endTime, setEndTime] = useState("10:50");
//
//  const fetchAll = async () => {
//    try {
//      const [ttRes, courseRes, roomRes] = await Promise.all([
//        client.get("/academics/timetables/"),
//        client.get("/academics/courses/"),
//        client.get("/academics/classrooms/"),
//      ]);
//      setItems(ttRes.data);
//      setCourses(courseRes.data);
//      setClassrooms(roomRes.data);
//    } catch (e) {
//      Alert.alert("Error", "Could not load timetable data");
//    }
//    setLoading(false);
//  };
//
//  useEffect(() => {
//    fetchAll();
//  }, []);
//
//  const handleAdd = async () => {
//    if (!courseId || !classroomId) {
//      Alert.alert("Missing fields", "Course ID and Classroom ID are required.");
//      return;
//    }
//    try {
//      await client.post("/academics/timetables/", {
//        course: parseInt(courseId),
//        classroom: parseInt(classroomId),
//        day,
//        start_time: startTime,
//        end_time: endTime,
//      });
//      setCourseId("");
//      setClassroomId("");
//      fetchAll();
//    } catch (e) {
//      Alert.alert(
//        "Error",
//        JSON.stringify(e.response?.data) || "Could not add timetable entry",
//      );
//    }
//  };
//
//  if (loading) return <ActivityIndicator style={styles.tabLoading} color={colors.primary} />;
//
//  return (
//    <View style={styles.tabContainer}>
//      <Text style={styles.sectionTitle}>Add Timetable Entry</Text>
//
//      <Text style={styles.hint}>Courses:</Text>
//      {courses.map((c) => (
//        <Text key={c.id} style={styles.hint}>
//          #{c.id} — {c.code}
//        </Text>
//      ))}
//      <Input
//        placeholder="Course ID"
//        value={courseId}
//        onChangeText={setCourseId}
//        keyboardType="numeric"
//      />
//
//      <Text style={styles.hint}>Classrooms:</Text>
//      {classrooms.map((c) => (
//        <Text key={c.id} style={styles.hint}>
//          #{c.id} — {c.name}
//        </Text>
//      ))}
//      <Input
//        placeholder="Classroom ID"
//        value={classroomId}
//        onChangeText={setClassroomId}
//        keyboardType="numeric"
//      />
//
//      <Input
//        placeholder="Day (MON/TUE/WED/THU/FRI/SAT)"
//        value={day}
//        onChangeText={setDay}
//      />
//      <Input
//        placeholder="Start time (HH:MM)"
//        value={startTime}
//        onChangeText={setStartTime}
//      />
//      <Input
//        placeholder="End time (HH:MM)"
//        value={endTime}
//        onChangeText={setEndTime}
//      />
//
//      <Button
//        title="Add Timetable Entry"
//        onPress={handleAdd}
//        style={styles.addBtn}
//      />
//
//      <Text style={styles.sectionTitle}>Existing Timetable</Text>
//      <FlatList
//        data={items}
//        keyExtractor={(item) => item.id.toString()}
//        renderItem={({ item }) => (
//          <Card style={styles.listRow}>
//            <Text style={styles.listRowTitle}>
//              {item.course_code} — {item.classroom_name}
//            </Text>
//            <Text style={styles.listRowSub}>
//              {item.day} {item.start_time}-{item.end_time}
//            </Text>
//          </Card>
//        )}
//        ListEmptyComponent={
//          <Text style={styles.emptyText}>No timetable entries yet.</Text>
//        }
//      />
//    </View>
//  );
//}
//
//// ---------------------------------------------------------------------------
//// Enrollments tab — fully tap-based, no typing IDs
//// ---------------------------------------------------------------------------
//function EnrollmentsTab() {
//  const [students, setStudents] = useState([]);
//  const [courses, setCourses] = useState([]);
//  const [enrollments, setEnrollments] = useState([]);
//  const [loading, setLoading] = useState(true);
//  const [selectedStudent, setSelectedStudent] = useState(null);
//  const [selectedCourse, setSelectedCourse] = useState(null);
//  const [enrolling, setEnrolling] = useState(false);
//  const [removingId, setRemovingId] = useState(null);
//
//  const fetchAll = async () => {
//    try {
//      const [studentsRes, coursesRes, enrollmentsRes] = await Promise.all([
//        client.get("/academics/students/"),
//        client.get("/academics/courses/"),
//        client.get("/academics/enrollments/"),
//      ]);
//      setStudents(studentsRes.data);
//      setCourses(coursesRes.data);
//      setEnrollments(enrollmentsRes.data);
//    } catch (e) {
//      Alert.alert("Error", "Could not load enrollment data");
//    }
//    setLoading(false);
//  };
//
//  useEffect(() => {
//    fetchAll();
//  }, []);
//
//  const handleEnroll = async () => {
//    if (!selectedStudent || !selectedCourse) {
//      Alert.alert("Select both", "Pick a student and a course first.");
//      return;
//    }
//    setEnrolling(true);
//    try {
//      await client.post("/academics/enrollments/", {
//        student: selectedStudent.id,
//        course: selectedCourse.id,
//      });
//      setSelectedStudent(null);
//      setSelectedCourse(null);
//      fetchAll();
//    } catch (e) {
//      Alert.alert(
//        "Error",
//        JSON.stringify(e.response?.data) || "Could not add enrollment",
//      );
//    }
//    setEnrolling(false);
//  };
//
//  const handleRemove = async (enrollmentId) => {
//    setRemovingId(enrollmentId);
//    try {
//      await client.delete(`/academics/enrollments/${enrollmentId}/`);
//      fetchAll();
//    } catch (e) {
//      Alert.alert("Error", "Could not remove enrollment");
//    }
//    setRemovingId(null);
//  };
//
//  if (loading) return <ActivityIndicator style={styles.tabLoading} color={colors.primary} />;
//
//  return (
//    <View style={styles.tabContainer}>
//      <Text style={styles.sectionTitle}>1. Select a Student</Text>
//      <FlatList
//        data={students}
//        horizontal
//        showsHorizontalScrollIndicator={false}
//        keyExtractor={(item) => item.id.toString()}
//        style={styles.chipRow}
//        renderItem={({ item }) => {
//          const isSelected = selectedStudent?.id === item.id;
//          return (
//            <Pressable
//              onPress={() => setSelectedStudent(item)}
//              style={[styles.chip, isSelected && styles.chipSelected]}
//            >
//              <Text style={[styles.chipText, isSelected && styles.chipTextSelected]}>
//                {item.display_name}
//              </Text>
//            </Pressable>
//          );
//        }}
//        ListEmptyComponent={<Text style={styles.emptyText}>No students found.</Text>}
//      />
//
//      <Text style={styles.sectionTitle}>2. Select a Course</Text>
//      <FlatList
//        data={courses}
//        horizontal
//        showsHorizontalScrollIndicator={false}
//        keyExtractor={(item) => item.id.toString()}
//        style={styles.chipRow}
//        renderItem={({ item }) => {
//          const isSelected = selectedCourse?.id === item.id;
//          return (
//            <Pressable
//              onPress={() => setSelectedCourse(item)}
//              style={[styles.chip, isSelected && styles.chipSelected]}
//            >
//              <Text style={[styles.chipText, isSelected && styles.chipTextSelected]}>
//                {item.code}
//              </Text>
//            </Pressable>
//          );
//        }}
//        ListEmptyComponent={<Text style={styles.emptyText}>No courses found.</Text>}
//      />
//
//      <Button
//        title={enrolling ? "Enrolling..." : "Enroll Student"}
//        onPress={handleEnroll}
//        disabled={enrolling || !selectedStudent || !selectedCourse}
//        loading={enrolling}
//        style={styles.addBtn}
//      />
//
//      <Text style={styles.sectionTitle}>Existing Enrollments</Text>
//      <FlatList
//        data={enrollments}
//        keyExtractor={(item) => item.id.toString()}
//        renderItem={({ item }) => (
//          <Card style={styles.enrollmentRow}>
//            <View style={{ flex: 1 }}>
//              <Text style={styles.listRowTitle}>{item.student_name}</Text>
//              <Text style={styles.listRowSub}>
//                {item.course_code} — {item.course_name}
//              </Text>
//            </View>
//            <Button
//              title={removingId === item.id ? "..." : "Remove"}
//              onPress={() => handleRemove(item.id)}
//              disabled={removingId === item.id}
//              variant="danger"
//              style={styles.removeBtn}
//            />
//          </Card>
//        )}
//        ListEmptyComponent={
//          <Text style={styles.emptyText}>No enrollments yet.</Text>
//        }
//      />
//    </View>
//  );
//}
//
//const styles = StyleSheet.create({
//  tabRow: {
//    flexDirection: "row",
//    marginBottom: spacing.md,
//  },
//  tab: {
//    flex: 1,
//    paddingVertical: spacing.sm,
//    alignItems: "center",
//    borderBottomWidth: 2,
//    borderBottomColor: colors.border,
//  },
//  tabActive: {
//    borderBottomColor: colors.roleAdmin,
//  },
//  tabText: {
//    ...typography.caption,
//    color: colors.textSecondary,
//  },
//  tabTextActive: {
//    color: colors.roleAdmin,
//    fontWeight: "600",
//  },
//  tabContainer: {
//    flex: 1,
//  },
//  tabLoading: {
//    marginTop: spacing.lg,
//  },
//  sectionTitle: {
//    ...typography.h3,
//    color: colors.textPrimary,
//    marginTop: spacing.md,
//    marginBottom: spacing.sm,
//  },
//  hint: {
//    ...typography.caption,
//    color: colors.textSecondary,
//    marginBottom: spacing.xs / 2,
//  },
//  addBtn: {
//    marginBottom: spacing.sm,
//  },
//  listRow: {
//    marginBottom: spacing.sm,
//  },
//  listRowTitle: {
//    ...typography.bodyBold,
//    color: colors.textPrimary,
//  },
//  listRowSub: {
//    ...typography.caption,
//    color: colors.textSecondary,
//    marginTop: 2,
//  },
//  emptyText: {
//    ...typography.body,
//    color: colors.textSecondary,
//  },
//  logoutBtn: {
//    marginTop: spacing.md,
//  },
//  chipRow: {
//    marginBottom: spacing.sm,
//  },
//  chip: {
//    paddingVertical: spacing.sm,
//    paddingHorizontal: spacing.md,
//    borderRadius: radius.pill,
//    borderWidth: 1.5,
//    borderColor: colors.border,
//    backgroundColor: colors.surface,
//    marginRight: spacing.sm,
//  },
//  chipSelected: {
//    backgroundColor: colors.roleAdmin,
//    borderColor: colors.roleAdmin,
//  },
//  chipText: {
//    ...typography.caption,
//    color: colors.textPrimary,
//  },
//  chipTextSelected: {
//    color: colors.surface,
//    fontWeight: "600",
//  },
//  enrollmentRow: {
//    flexDirection: "row",
//    justifyContent: "space-between",
//    alignItems: "center",
//  },
//  removeBtn: {
//    minHeight: 36,
//    paddingHorizontal: spacing.sm,
//    marginLeft: spacing.sm,
//  },
//});


import { useState, useEffect } from "react";
import {
  View,
  Text,
  Pressable,
  FlatList,
  Alert,
  StyleSheet,
  ActivityIndicator,
} from "react-native";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { Ionicons } from "@expo/vector-icons";
import * as FileSystem from "expo-file-system/legacy";
import * as Sharing from "expo-sharing";
import client from "../../api/client";

import Screen from "../../components/Screen";
import Header from "../../components/Header";
import Card from "../../components/Card";
import Input from "../../components/Input";
import Button from "../../components/Button";
import EmptyState from "../../components/EmptyState";
import StatusBadge from "../../components/StatusBadge";
import { colors, typography, spacing, radius } from "../../theme";
import { getErrorMessage } from "../../utils/errorMessage";

const TABS = ["Dashboard", "Departments", "Classrooms", "Courses", "Students", "Timetable", "Enrollments", "Attendance"];

export default function AdminHomeScreen({ navigation }) {
  const [activeTab, setActiveTab] = useState("Dashboard");

  const handleLogout = async () => {
    await AsyncStorage.clear();
    navigation.replace("Login");
  };

  return (
    <Screen>
      <Header title="Admin Dashboard" subtitle="Admin" role="admin" />

      <View style={styles.tabRow}>
        {TABS.map((tab) => (
          <Pressable
            key={tab}
            onPress={() => setActiveTab(tab)}
            style={[styles.tab, activeTab === tab && styles.tabActive]}
          >
            <Text style={[styles.tabText, activeTab === tab && styles.tabTextActive]}>
              {tab}
            </Text>
          </Pressable>
        ))}
      </View>

      <View style={styles.tabBody}>
        {activeTab === "Dashboard" && <DashboardTab />}
        {activeTab === "Departments" && <DepartmentsTab />}
        {activeTab === "Classrooms" && <ClassroomsTab />}
        {activeTab === "Courses" && <CoursesTab />}
        {activeTab === "Students" && <StudentsTab />}
        {activeTab === "Timetable" && <TimetableTab />}
        {activeTab === "Enrollments" && <EnrollmentsTab />}
        {activeTab === "Attendance" && <AttendanceTab />}
      </View>

      <Button title="Log out" onPress={handleLogout} variant="ghost" style={styles.logoutBtn} />
    </Screen>
  );
}

// ---------------------------------------------------------------------------
// Dashboard tab
// ---------------------------------------------------------------------------
function DashboardTab() {
  const [stats, setStats] = useState(null);
  const [statsError, setStatsError] = useState(null);

  const [todayBreakdown, setTodayBreakdown] = useState(null);
  const [todayError, setTodayError] = useState(null);

  const [activeSessions, setActiveSessions] = useState(null);
  const [activeError, setActiveError] = useState(null);

  const [recentActivity, setRecentActivity] = useState(null);
  const [recentError, setRecentError] = useState(null);

  const [lowAttendance, setLowAttendance] = useState([]);

  const fetchStats = async () => {
    setStatsError(null);
    try {
      const res = await client.get("/admin/dashboard/");
      setStats(res.data);
    } catch (e) {
      setStatsError(getErrorMessage(e));
    }
  };

  const fetchTodayBreakdown = async () => {
    setTodayError(null);
    try {
      const today = new Date().toISOString().split("T")[0];
      const base = `/admin/attendance/reports/?from_date=${today}&to_date=${today}`;
      const [presentRes, flaggedRes, allRes] = await Promise.all([
        client.get(`${base}&status=PRESENT`),
        client.get(`${base}&status=FLAGGED`),
        client.get(base),
      ]);
      const present = presentRes.data.total_records;
      const flagged = flaggedRes.data.total_records;
      const total = allRes.data.total_records;
      const absent = Math.max(total - present - flagged, 0);
      setTodayBreakdown({ present, flagged, absent, total });
    } catch (e) {
      setTodayError(getErrorMessage(e));
    }
  };

  const fetchActiveSessions = async () => {
    setActiveError(null);
    try {
      const res = await client.get("/admin/attendance/sessions/?status=ACTIVE");
      setActiveSessions(res.data.results);
    } catch (e) {
      setActiveError(getErrorMessage(e));
    }
  };

  const fetchRecentActivity = async () => {
    setRecentError(null);
    try {
      const res = await client.get("/admin/attendance/sessions/?");
      setRecentActivity(res.data.results.slice(0, 5));
    } catch (e) {
      setRecentError(getErrorMessage(e));
    }
  };

  const fetchLowAttendance = async () => {
    try {
      const res = await client.get("/admin/attendance/low-attendance/?threshold=75");
      setLowAttendance(res.data);
    } catch (e) {
      // Non-critical section — silently skip.
    }
  };

  useEffect(() => {
    fetchStats();
    fetchTodayBreakdown();
    fetchActiveSessions();
    fetchRecentActivity();
    fetchLowAttendance();
  }, []);

  const greeting = (() => {
    const hour = new Date().getHours();
    if (hour < 12) return "Good Morning";
    if (hour < 17) return "Good Afternoon";
    return "Good Evening";
  })();

  return (
    <FlatList
      style={styles.tabContainer}
      data={[]}
      keyExtractor={() => "x"}
      renderItem={null}
      ListHeaderComponent={
        <View>
          <Text style={styles.greeting}>{greeting}, Admin 👋</Text>
          <Text style={styles.greetingSub}>Here's today's attendance overview.</Text>

          {statsError ? (
            <SectionError message={statsError} onRetry={fetchStats} />
          ) : !stats ? (
            <ActivityIndicator style={styles.sectionLoading} color={colors.primary} />
          ) : (
            <>
              <View style={styles.statGrid}>
                <StatCard icon="school-outline" label="Students" value={stats.total_students} />
                <StatCard icon="person-outline" label="Faculty" value={stats.total_faculty} />
                <StatCard icon="book-outline" label="Courses" value={stats.total_courses} />
                <StatCard icon="radio-outline" label="Active Now" value={stats.active_sessions} />
              </View>
              <View style={styles.statGridSecondary}>
                <StatCard small icon="business-outline" label="Departments" value={stats.total_departments} />
                <StatCard small icon="location-outline" label="Classrooms" value={stats.total_classrooms} />
                <StatCard small icon="people-outline" label="Enrollments" value={stats.total_enrollments} />
              </View>
            </>
          )}

          <Text style={styles.sectionTitle}>Today's Attendance</Text>
          {todayError ? (
            <SectionError message={todayError} onRetry={fetchTodayBreakdown} />
          ) : !todayBreakdown ? (
            <ActivityIndicator style={styles.sectionLoading} color={colors.primary} />
          ) : todayBreakdown.total === 0 ? (
            <EmptyState title="No Attendance Today" message="No attendance has been marked yet today." />
          ) : (
            <Card>
              <Text style={styles.overallPercentage}>
                {Math.round(((todayBreakdown.present + todayBreakdown.flagged) / todayBreakdown.total) * 100)}%
              </Text>
              <Text style={styles.overallSub}>Overall attendance today</Text>
              <AttendanceBar label="Present" count={todayBreakdown.present} total={todayBreakdown.total} color={colors.present} />
              <AttendanceBar label="Flagged" count={todayBreakdown.flagged} total={todayBreakdown.total} color={colors.flagged} />
              <AttendanceBar label="Absent" count={todayBreakdown.absent} total={todayBreakdown.total} color={colors.absent} />
            </Card>
          )}

          <Text style={styles.sectionTitle}>Active Sessions</Text>
          {activeError ? (
            <SectionError message={activeError} onRetry={fetchActiveSessions} />
          ) : !activeSessions ? (
            <ActivityIndicator style={styles.sectionLoading} color={colors.primary} />
          ) : activeSessions.length === 0 ? (
            <EmptyState title="No Active Lectures" message="There are currently no live attendance sessions." />
          ) : (
            activeSessions.map((s) => (
              <Card key={s.id} style={styles.activeSessionCard}>
                <View style={styles.liveRow}>
                  <View style={styles.liveDot} />
                  <Text style={styles.liveLabel}>LIVE</Text>
                </View>
                <Text style={styles.listRowTitle}>{s.course_code} — {s.course_name}</Text>
                <Text style={styles.listRowSub}>
                  {s.faculty_name} · {s.classroom_name} · Started{" "}
                  {s.start_time ? new Date(s.start_time).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) : ""}
                </Text>
                <Text style={styles.sessionCounts}>
                  {s.present} Present   {s.flagged} Flagged   {s.absent} Absent
                </Text>
              </Card>
            ))
          )}

          <Text style={styles.sectionTitle}>Recent Activity</Text>
          {recentError ? (
            <SectionError message={recentError} onRetry={fetchRecentActivity} />
          ) : !recentActivity ? (
            <ActivityIndicator style={styles.sectionLoading} color={colors.primary} />
          ) : recentActivity.length === 0 ? (
            <EmptyState title="No Recent Activity" message="Session activity will appear here." />
          ) : (
            <Card>
              {recentActivity.map((s, i) => (
                <View key={s.id} style={[styles.activityRow, i < recentActivity.length - 1 && styles.activityRowBorder]}>
                  <View style={[styles.activityDot, { backgroundColor: s.is_active ? colors.present : colors.textDisabled }]} />
                  <View style={{ flex: 1 }}>
                    <Text style={styles.activityText}>
                      {s.course_code} session {s.is_active ? "started" : "ended"}
                    </Text>
                    <Text style={styles.activitySub}>
                      {s.faculty_name} ·{" "}
                      {s.start_time ? new Date(s.start_time).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) : ""}
                    </Text>
                  </View>
                </View>
              ))}
            </Card>
          )}

          {lowAttendance.length > 0 && (
            <>
              <Text style={styles.sectionTitle}>Students Requiring Attention</Text>
              {lowAttendance.slice(0, 5).map((item, i) => (
                <Card key={`${item.student_id}-${item.course_id}-${i}`} style={styles.lowAttendanceRow}>
                  <View style={{ flex: 1 }}>
                    <Text style={styles.listRowTitle}>{item.student_name}</Text>
                    <Text style={styles.listRowSub}>{item.course_code} — {item.course_name}</Text>
                  </View>
                  <Text style={styles.lowPercentage}>{item.attendance_percentage}%</Text>
                </Card>
              ))}
            </>
          )}
        </View>
      }
    />
  );
}

function SectionError({ message, onRetry }) {
  return (
    <Card>
      <Text style={styles.sectionErrorText}>{message}</Text>
      <Button title="Try Again" onPress={onRetry} variant="outline" style={{ marginTop: spacing.sm }} />
    </Card>
  );
}

function AttendanceBar({ label, count, total, color }) {
  const pct = total > 0 ? Math.round((count / total) * 100) : 0;
  return (
    <View style={styles.barRow}>
      <Text style={styles.barLabel}>{label}</Text>
      <View style={styles.barTrack}>
        <View style={[styles.barFill, { width: `${pct}%`, backgroundColor: color }]} />
      </View>
      <Text style={styles.barPercentage}>{pct}%</Text>
    </View>
  );
}

function StatCard({ icon, label, value, small }) {
  return (
    <Card style={[styles.statCard, small && styles.statCardSmall]} noPadding={false}>
      <Ionicons name={icon} size={small ? 16 : 20} color={colors.roleAdmin} style={styles.statIcon} />
      <Text style={[styles.statValue, small && styles.statValueSmall]}>{value}</Text>
      <Text style={styles.statLabel}>{label}</Text>
    </Card>
  );
}

// ---------------------------------------------------------------------------
// Departments tab
// ---------------------------------------------------------------------------
function DepartmentsTab() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [name, setName] = useState("");
  const [code, setCode] = useState("");
  const [saving, setSaving] = useState(false);

  const fetchItems = async () => {
    try {
      const res = await client.get("/academics/departments/");
      setItems(res.data);
    } catch (e) {
      Alert.alert("Unable to Load Departments", getErrorMessage(e));
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchItems();
  }, []);

  const handleAdd = async () => {
    if (!name || !code) {
      Alert.alert("Missing fields", "Name and code are required.");
      return;
    }
    setSaving(true);
    try {
      await client.post("/academics/departments/", { name, code });
      setName("");
      setCode("");
      fetchItems();
    } catch (e) {
      Alert.alert("Unable to Add Department", getErrorMessage(e));
    }
    setSaving(false);
  };

  if (loading) return <ActivityIndicator style={styles.tabLoading} color={colors.primary} />;

  return (
    <FlatList
      style={styles.tabContainer}
      data={items}
      keyExtractor={(item) => item.id.toString()}
      ListHeaderComponent={
        <View>
          <Text style={styles.sectionTitle}>Add Department</Text>
          <Input placeholder="Department name" value={name} onChangeText={setName} />
          <Input placeholder="Code (e.g. CS)" value={code} onChangeText={setCode} />
          <Button title={saving ? "Adding..." : "Add Department"} onPress={handleAdd} loading={saving} style={styles.addBtn} />
          <Text style={styles.sectionTitle}>Existing Departments</Text>
        </View>
      }
      renderItem={({ item }) => (
        <Card style={styles.listRow}>
          <Text style={styles.listRowTitle}>#{item.id} — {item.name} ({item.code})</Text>
        </Card>
      )}
      ListEmptyComponent={<EmptyState title="No Departments Found" message="Add your first department above." />}
    />
  );
}

// ---------------------------------------------------------------------------
// Classrooms tab
// ---------------------------------------------------------------------------
function ClassroomsTab() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [name, setName] = useState("");
  const [lat, setLat] = useState("");
  const [lng, setLng] = useState("");
  const [radius, setRadius] = useState("50");
  const [saving, setSaving] = useState(false);

  const fetchItems = async () => {
    try {
      const res = await client.get("/academics/classrooms/");
      setItems(res.data);
    } catch (e) {
      Alert.alert("Unable to Load Classrooms", getErrorMessage(e));
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchItems();
  }, []);

  const handleAdd = async () => {
    if (!name || !lat || !lng) {
      Alert.alert("Missing fields", "Name, latitude, and longitude are required.");
      return;
    }
    setSaving(true);
    try {
      await client.post("/academics/classrooms/", {
        name,
        latitude: parseFloat(lat).toFixed(6),
        longitude: parseFloat(lng).toFixed(6),
        radius_meters: parseInt(radius) || 50,
      });
      setName("");
      setLat("");
      setLng("");
      setRadius("50");
      fetchItems();
    } catch (e) {
      Alert.alert("Unable to Add Classroom", getErrorMessage(e));
    }
    setSaving(false);
  };

  if (loading) return <ActivityIndicator style={styles.tabLoading} color={colors.primary} />;

  return (
    <FlatList
      style={styles.tabContainer}
      data={items}
      keyExtractor={(item) => item.id.toString()}
      ListHeaderComponent={
        <View>
          <Text style={styles.sectionTitle}>Add Classroom</Text>
          <Input placeholder="Room name" value={name} onChangeText={setName} />
          <Input placeholder="Latitude" value={lat} onChangeText={setLat} keyboardType="numeric" />
          <Input placeholder="Longitude" value={lng} onChangeText={setLng} keyboardType="numeric" />
          <Input placeholder="Radius (meters)" value={radius} onChangeText={setRadius} keyboardType="numeric" />
          <Button title={saving ? "Adding..." : "Add Classroom"} onPress={handleAdd} loading={saving} style={styles.addBtn} />
          <Text style={styles.sectionTitle}>Existing Classrooms</Text>
        </View>
      }
      renderItem={({ item }) => (
        <Card style={styles.listRow}>
          <Text style={styles.listRowTitle}>{item.name}</Text>
          <Text style={styles.listRowSub}>{item.latitude}, {item.longitude} · {item.radius_meters}m radius</Text>
        </Card>
      )}
      ListEmptyComponent={<EmptyState title="No Classrooms Found" message="Add your first classroom above." />}
    />
  );
}

// ---------------------------------------------------------------------------
// Courses tab
// ---------------------------------------------------------------------------
function CoursesTab() {
  const [items, setItems] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [name, setName] = useState("");
  const [code, setCode] = useState("");
  const [departmentId, setDepartmentId] = useState("");
  const [facultyId, setFacultyId] = useState("");
  const [saving, setSaving] = useState(false);

  const fetchAll = async () => {
    try {
      const [coursesRes, deptRes] = await Promise.all([
        client.get("/academics/courses/"),
        client.get("/academics/departments/"),
      ]);
      setItems(coursesRes.data);
      setDepartments(deptRes.data);
    } catch (e) {
      Alert.alert("Unable to Load Courses", getErrorMessage(e));
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchAll();
  }, []);

  const handleAdd = async () => {
    if (!name || !code || !departmentId) {
      Alert.alert("Missing fields", "Name, code, and department ID are required.");
      return;
    }
    setSaving(true);
    try {
      await client.post("/academics/courses/", {
        name,
        code,
        department: parseInt(departmentId),
        faculty: facultyId ? parseInt(facultyId) : null,
      });
      setName("");
      setCode("");
      setDepartmentId("");
      setFacultyId("");
      fetchAll();
    } catch (e) {
      Alert.alert("Unable to Add Course", getErrorMessage(e));
    }
    setSaving(false);
  };

  if (loading) return <ActivityIndicator style={styles.tabLoading} color={colors.primary} />;

  return (
    <FlatList
      style={styles.tabContainer}
      data={items}
      keyExtractor={(item) => item.id.toString()}
      ListHeaderComponent={
        <View>
          <Text style={styles.sectionTitle}>Add Course</Text>
          <Input placeholder="Course name" value={name} onChangeText={setName} />
          <Input placeholder="Course code (e.g. CS301)" value={code} onChangeText={setCode} />
          <Input placeholder="Department ID (see list below)" value={departmentId} onChangeText={setDepartmentId} keyboardType="numeric" />
          <Input placeholder="Faculty user ID (optional)" value={facultyId} onChangeText={setFacultyId} keyboardType="numeric" />
          <Button title={saving ? "Adding..." : "Add Course"} onPress={handleAdd} loading={saving} style={styles.addBtn} />

          <Text style={styles.sectionTitle}>Departments (for reference)</Text>
          {departments.map((d) => (
            <Text key={d.id} style={styles.hint}>#{d.id} — {d.name} ({d.code})</Text>
          ))}

          <Text style={styles.sectionTitle}>Existing Courses</Text>
        </View>
      }
      renderItem={({ item }) => (
        <Card style={styles.listRow}>
          <Text style={styles.listRowTitle}>{item.code} — {item.name}</Text>
          <Text style={styles.listRowSub}>{item.department_name} · Faculty: {item.faculty_name || "unassigned"}</Text>
        </Card>
      )}
      ListEmptyComponent={<EmptyState title="No Courses Found" message="Add your first course above." />}
    />
  );
}

// ---------------------------------------------------------------------------
// Students tab
// ---------------------------------------------------------------------------
function StudentsTab() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [saving, setSaving] = useState(false);

  const fetchItems = async () => {
    try {
      const res = await client.get("/admin/users/students/");
      setItems(res.data);
    } catch (e) {
      Alert.alert("Unable to Load Students", getErrorMessage(e));
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchItems();
  }, []);

  const handleAdd = async () => {
    if (!username || !password) {
      Alert.alert("Missing fields", "Username and password are required.");
      return;
    }
    setSaving(true);
    try {
      await client.post("/admin/users/students/", {
        username,
        password,
        first_name: firstName,
        last_name: lastName,
        email,
      });
      setFirstName("");
      setLastName("");
      setUsername("");
      setEmail("");
      setPassword("");
      Alert.alert("Student added successfully.");
      fetchItems();
    } catch (e) {
      Alert.alert("Unable to Add Student", getErrorMessage(e));
    }
    setSaving(false);
  };

  const handleDeactivate = (student) => {
    Alert.alert(
      `Deactivate ${student.first_name || student.username}?`,
      "This student will no longer be able to log in. Their attendance history is preserved.",
      [
        { text: "Cancel", style: "cancel" },
        {
          text: "Deactivate",
          style: "destructive",
          onPress: async () => {
            try {
              await client.delete(`/admin/users/students/${student.id}/`);
              fetchItems();
            } catch (e) {
              Alert.alert("Unable to Deactivate", getErrorMessage(e));
            }
          },
        },
      ],
    );
  };

  if (loading) return <ActivityIndicator style={styles.tabLoading} color={colors.primary} />;

  return (
    <FlatList
      style={styles.tabContainer}
      data={items}
      keyExtractor={(item) => item.id.toString()}
      ListHeaderComponent={
        <View>
          <Text style={styles.sectionTitle}>Add Student</Text>
          <Input placeholder="First name" value={firstName} onChangeText={setFirstName} />
          <Input placeholder="Last name" value={lastName} onChangeText={setLastName} />
          <Input placeholder="Username" value={username} onChangeText={setUsername} autoCapitalize="none" />
          <Input placeholder="Email (optional)" value={email} onChangeText={setEmail} autoCapitalize="none" keyboardType="email-address" />
          <Input placeholder="Password" value={password} onChangeText={setPassword} secureTextEntry />
          <Button title={saving ? "Adding..." : "Add Student"} onPress={handleAdd} loading={saving} style={styles.addBtn} />
          <Text style={styles.sectionTitle}>Existing Students</Text>
        </View>
      }
      renderItem={({ item }) => {
        const fullName = [item.first_name, item.last_name].filter(Boolean).join(" ") || item.username;
        return (
          <Card style={styles.studentRow}>
            <View style={{ flex: 1 }}>
              <Text style={styles.listRowTitle}>
                {fullName}{!item.is_active && <Text style={styles.inactiveTag}>  (inactive)</Text>}
              </Text>
              <Text style={styles.listRowSub}>@{item.username}{item.email ? ` · ${item.email}` : ""}</Text>
            </View>
            {item.is_active && (
              <Button title="Deactivate" onPress={() => handleDeactivate(item)} variant="danger" style={styles.smallBtn} />
            )}
          </Card>
        );
      }}
      ListEmptyComponent={<EmptyState title="No Students Found" message="Add your first student above." />}
    />
  );
}

// ---------------------------------------------------------------------------
// Timetable tab
// ---------------------------------------------------------------------------
function TimetableTab() {
  const [items, setItems] = useState([]);
  const [courses, setCourses] = useState([]);
  const [classrooms, setClassrooms] = useState([]);
  const [loading, setLoading] = useState(true);
  const [courseId, setCourseId] = useState("");
  const [classroomId, setClassroomId] = useState("");
  const [day, setDay] = useState("MON");
  const [startTime, setStartTime] = useState("10:00");
  const [endTime, setEndTime] = useState("10:50");
  const [saving, setSaving] = useState(false);

  const fetchAll = async () => {
    try {
      const [ttRes, courseRes, roomRes] = await Promise.all([
        client.get("/academics/timetables/"),
        client.get("/academics/courses/"),
        client.get("/academics/classrooms/"),
      ]);
      setItems(ttRes.data);
      setCourses(courseRes.data);
      setClassrooms(roomRes.data);
    } catch (e) {
      Alert.alert("Unable to Load Timetable", getErrorMessage(e));
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchAll();
  }, []);

  const handleAdd = async () => {
    if (!courseId || !classroomId) {
      Alert.alert("Missing fields", "Course ID and Classroom ID are required.");
      return;
    }
    setSaving(true);
    try {
      await client.post("/academics/timetables/", {
        course: parseInt(courseId),
        classroom: parseInt(classroomId),
        day,
        start_time: startTime,
        end_time: endTime,
      });
      setCourseId("");
      setClassroomId("");
      fetchAll();
    } catch (e) {
      Alert.alert("Unable to Add Timetable Entry", getErrorMessage(e));
    }
    setSaving(false);
  };

  if (loading) return <ActivityIndicator style={styles.tabLoading} color={colors.primary} />;

  return (
    <FlatList
      style={styles.tabContainer}
      data={items}
      keyExtractor={(item) => item.id.toString()}
      ListHeaderComponent={
        <View>
          <Text style={styles.sectionTitle}>Add Timetable Entry</Text>

          <Text style={styles.hint}>Courses:</Text>
          {courses.map((c) => (
            <Text key={c.id} style={styles.hint}>#{c.id} — {c.code}</Text>
          ))}
          <Input placeholder="Course ID" value={courseId} onChangeText={setCourseId} keyboardType="numeric" />

          <Text style={styles.hint}>Classrooms:</Text>
          {classrooms.map((c) => (
            <Text key={c.id} style={styles.hint}>#{c.id} — {c.name}</Text>
          ))}
          <Input placeholder="Classroom ID" value={classroomId} onChangeText={setClassroomId} keyboardType="numeric" />

          <Input placeholder="Day (MON/TUE/WED/THU/FRI/SAT)" value={day} onChangeText={setDay} />
          <Input placeholder="Start time (HH:MM)" value={startTime} onChangeText={setStartTime} />
          <Input placeholder="End time (HH:MM)" value={endTime} onChangeText={setEndTime} />

          <Button title={saving ? "Adding..." : "Add Timetable Entry"} onPress={handleAdd} loading={saving} style={styles.addBtn} />
          <Text style={styles.sectionTitle}>Existing Timetable</Text>
        </View>
      }
      renderItem={({ item }) => (
        <Card style={styles.listRow}>
          <Text style={styles.listRowTitle}>{item.course_code} — {item.classroom_name}</Text>
          <Text style={styles.listRowSub}>{item.day} {item.start_time}-{item.end_time}</Text>
        </Card>
      )}
      ListEmptyComponent={<EmptyState title="No Timetable Entries" message="Add your first entry above." />}
    />
  );
}

// ---------------------------------------------------------------------------
// Enrollments tab
// ---------------------------------------------------------------------------
function EnrollmentsTab() {
  const [students, setStudents] = useState([]);
  const [courses, setCourses] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [enrollments, setEnrollments] = useState([]);
  const [loading, setLoading] = useState(true);

  const [studentSearch, setStudentSearch] = useState("");
  const [selectedDepartmentId, setSelectedDepartmentId] = useState(null);
  const [selectedCourse, setSelectedCourse] = useState(null);
  const [selectedStudentIds, setSelectedStudentIds] = useState([]);
  const [enrolling, setEnrolling] = useState(false);
  const [removingId, setRemovingId] = useState(null);

  const fetchAll = async () => {
    try {
      const [studentsRes, coursesRes, deptRes, enrollmentsRes] = await Promise.all([
        client.get("/academics/students/"),
        client.get("/academics/courses/"),
        client.get("/academics/departments/"),
        client.get("/academics/enrollments/"),
      ]);
      setStudents(studentsRes.data);
      setCourses(coursesRes.data);
      setDepartments(deptRes.data);
      setEnrollments(enrollmentsRes.data);
    } catch (e) {
      Alert.alert("Unable to Load Enrollment Data", getErrorMessage(e));
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchAll();
  }, []);

  const visibleCourses = selectedDepartmentId
    ? courses.filter((c) => c.department === selectedDepartmentId)
    : courses;

  const visibleStudents = studentSearch.trim()
    ? students.filter((s) =>
        s.display_name?.toLowerCase().includes(studentSearch.trim().toLowerCase()),
      )
    : students;

  const toggleStudent = (id) => {
    setSelectedStudentIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id],
    );
  };

  const handleEnrollPress = () => {
    if (selectedStudentIds.length === 0 || !selectedCourse) {
      Alert.alert("Select both", "Pick at least one student and a course first.");
      return;
    }
    const n = selectedStudentIds.length;
    Alert.alert(
      `${n} ${n === 1 ? "student" : "students"} selected`,
      `Enroll ${n === 1 ? "this student" : "these students"} in ${selectedCourse.code}?`,
      [
        { text: "Cancel", style: "cancel" },
        { text: "Confirm Enrollment", onPress: confirmEnroll },
      ],
    );
  };

  const confirmEnroll = async () => {
    setEnrolling(true);
    try {
      const res = await client.post("/academics/enrollments/bulk/", {
        course_id: selectedCourse.id,
        student_ids: selectedStudentIds,
      });
      const { created, already_enrolled } = res.data;
      let message = `${created} student${created === 1 ? "" : "s"} enrolled successfully.`;
      if (already_enrolled > 0) {
        message += `\n${already_enrolled} ${already_enrolled === 1 ? "was" : "were"} already enrolled.`;
      }
      Alert.alert("Enrollment Complete", message);
      setSelectedStudentIds([]);
      setSelectedCourse(null);
      fetchAll();
    } catch (e) {
      Alert.alert("Enrollment Failed", getErrorMessage(e));
    }
    setEnrolling(false);
  };

  const handleRemove = (enrollment) => {
    Alert.alert(
      `Remove ${enrollment.student_name} from ${enrollment.course_name}?`,
      "This may affect future course attendance. Historical attendance records are not deleted.",
      [
        { text: "Cancel", style: "cancel" },
        {
          text: "Remove",
          style: "destructive",
          onPress: async () => {
            setRemovingId(enrollment.id);
            try {
              await client.delete(`/academics/enrollments/${enrollment.id}/`);
              fetchAll();
            } catch (e) {
              Alert.alert("Unable to Remove", getErrorMessage(e));
            }
            setRemovingId(null);
          },
        },
      ],
    );
  };

  if (loading) return <ActivityIndicator style={styles.tabLoading} color={colors.primary} />;

  return (
    <FlatList
      style={styles.tabContainer}
      data={enrollments}
      keyExtractor={(item) => item.id.toString()}
      ListHeaderComponent={
        <View>
          <Text style={styles.sectionTitle}>1. Filter by Department (optional)</Text>
          <FlatList
            data={departments}
            horizontal
            showsHorizontalScrollIndicator={false}
            keyExtractor={(item) => item.id.toString()}
            style={styles.chipRow}
            renderItem={({ item }) => {
              const isSelected = selectedDepartmentId === item.id;
              return (
                <Pressable
                  onPress={() => setSelectedDepartmentId(isSelected ? null : item.id)}
                  style={[styles.chip, isSelected && styles.chipSelected]}
                >
                  <Text style={[styles.chipText, isSelected && styles.chipTextSelected]}>{item.code}</Text>
                </Pressable>
              );
            }}
          />

          <Text style={styles.sectionTitle}>2. Select a Course</Text>
          <FlatList
            data={visibleCourses}
            horizontal
            showsHorizontalScrollIndicator={false}
            keyExtractor={(item) => item.id.toString()}
            style={styles.chipRow}
            renderItem={({ item }) => {
              const isSelected = selectedCourse?.id === item.id;
              return (
                <Pressable
                  onPress={() => setSelectedCourse(item)}
                  style={[styles.chip, isSelected && styles.chipSelected]}
                >
                  <Text style={[styles.chipText, isSelected && styles.chipTextSelected]}>{item.code}</Text>
                </Pressable>
              );
            }}
            ListEmptyComponent={<Text style={styles.emptyText}>No courses in this department.</Text>}
          />

          <Text style={styles.sectionTitle}>3. Select Students (tap to select multiple)</Text>
          <Input
            placeholder="Search students..."
            value={studentSearch}
            onChangeText={setStudentSearch}
            autoCapitalize="none"
            style={styles.searchInput}
          />
          <FlatList
            data={visibleStudents}
            horizontal
            showsHorizontalScrollIndicator={false}
            keyExtractor={(item) => item.id.toString()}
            style={styles.chipRow}
            renderItem={({ item }) => {
              const isSelected = selectedStudentIds.includes(item.id);
              return (
                <Pressable
                  onPress={() => toggleStudent(item.id)}
                  style={[styles.chip, isSelected && styles.chipSelected]}
                >
                  <Text style={[styles.chipText, isSelected && styles.chipTextSelected]}>
                    {isSelected ? "✓ " : ""}{item.display_name}
                  </Text>
                </Pressable>
              );
            }}
            ListEmptyComponent={<Text style={styles.emptyText}>No students match.</Text>}
          />

          <Button
            title={enrolling ? "Enrolling..." : `Enroll ${selectedStudentIds.length || ""} Student${selectedStudentIds.length === 1 ? "" : "s"}`}
            onPress={handleEnrollPress}
            disabled={enrolling || selectedStudentIds.length === 0 || !selectedCourse}
            loading={enrolling}
            style={styles.addBtn}
          />

          <Text style={styles.sectionTitle}>Existing Enrollments</Text>
        </View>
      }
      renderItem={({ item }) => (
        <Card style={styles.enrollmentRow}>
          <View style={{ flex: 1 }}>
            <Text style={styles.listRowTitle}>{item.student_name}</Text>
            <Text style={styles.listRowSub}>{item.course_code} — {item.course_name}</Text>
          </View>
          <Button
            title={removingId === item.id ? "..." : "Remove"}
            onPress={() => handleRemove(item)}
            disabled={removingId === item.id}
            variant="danger"
            style={styles.smallBtn}
          />
        </Card>
      )}
      ListEmptyComponent={<EmptyState title="No Enrollments Yet" message="Enroll students using the form above." />}
    />
  );
}

// ---------------------------------------------------------------------------
// Attendance tab — session list, filters, search, pagination, roster, and
// Export & Sync controls.
//
// FIX: handleSync / handleDownloadExcel / handleDownloadCsv and their
// backing state (exportCourses, selectedExportCourse, syncing,
// downloadingExcel, downloadingCsv) already existed but were never
// rendered — the "Export & Sync" Card block below is the piece that was
// missing, wiring those existing handlers to visible buttons.
// ---------------------------------------------------------------------------
function AttendanceTab() {
  const [summary, setSummary] = useState(null);
  const [sessions, setSessions] = useState([]);
  const [nextUrl, setNextUrl] = useState(null);
  const [loading, setLoading] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const [error, setError] = useState(null);
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [search, setSearch] = useState("");
  const [expandedId, setExpandedId] = useState(null);
  const [rosterCache, setRosterCache] = useState({});
  const [loadingRoster, setLoadingRoster] = useState(null);

  const [exportCourses, setExportCourses] = useState([]);
  const [selectedExportCourse, setSelectedExportCourse] = useState(null);
  const [syncing, setSyncing] = useState(false);
  const [downloadingExcel, setDownloadingExcel] = useState(false);
  const [downloadingCsv, setDownloadingCsv] = useState(false);

  useEffect(() => {
    client.get("/academics/courses/").then((res) => setExportCourses(res.data)).catch(() => {});
  }, []);

  const handleSync = async () => {
    setSyncing(true);
    try {
      const res = await client.post("/admin/attendance/sync/", {});
      const syncedCourses = Object.keys(res.data.synced || {});
      const failedCourses = res.data.failures || [];
      let message = `Synced ${syncedCourses.length} course${syncedCourses.length === 1 ? "" : "s"}.`;
      if (failedCourses.length > 0) {
        message += `\n${failedCourses.length} failed — attendance data in the database is safe regardless.`;
      }
      Alert.alert("Sync Complete", message);
    } catch (e) {
      Alert.alert("Sync Failed", getErrorMessage(e));
    }
    setSyncing(false);
  };

  const downloadAndShare = async (urlPath, filename, setLoadingFlag) => {
    setLoadingFlag(true);
    try {
      const token = await AsyncStorage.getItem("access_token");
      const baseURL = client.defaults.baseURL;
      const fileUri = FileSystem.documentDirectory + filename;

      const result = await FileSystem.downloadAsync(`${baseURL}${urlPath}`, fileUri, {
        headers: { Authorization: `Bearer ${token}` },
      });

      if (result.status === 404) {
        Alert.alert("No File Yet", "Run Sync first to generate this file.");
        return;
      }
      if (result.status !== 200) {
        Alert.alert("Download Failed", "Unable to download the file. Please try again.");
        return;
      }

      if (await Sharing.isAvailableAsync()) {
        await Sharing.shareAsync(result.uri);
      } else {
        Alert.alert("Downloaded", `Saved to ${result.uri}`);
      }
    } catch (e) {
      Alert.alert("Download Failed", "Unable to connect to the server.");
    }
    setLoadingFlag(false);
  };

  const handleDownloadExcel = () => {
    downloadAndShare("/admin/attendance/export/master-excel/", "Attendance_Master.xlsx", setDownloadingExcel);
  };

  const handleDownloadCsv = () => {
    if (!selectedExportCourse) {
      Alert.alert("Select a course first");
      return;
    }
    const filename = `${selectedExportCourse.name.replace(/\s+/g, "_")}.csv`;
    downloadAndShare(
      `/admin/attendance/export/course-csv/?course_id=${selectedExportCourse.id}`,
      filename,
      setDownloadingCsv,
    );
  };

  const buildQuery = () => {
    const params = [];
    if (statusFilter !== "ALL") params.push(`status=${statusFilter}`);
    if (search.trim()) params.push(`search=${encodeURIComponent(search.trim())}`);
    return params.length ? `?${params.join("&")}` : "";
  };

  const fetchSessions = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await client.get(`/admin/attendance/sessions/${buildQuery()}`);
      setSessions(res.data.results);
      setSummary(res.data.summary);
      setNextUrl(res.data.next);
    } catch (e) {
      setError(getErrorMessage(e));
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchSessions();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [statusFilter]);

  const handleLoadMore = async () => {
    if (!nextUrl) return;
    setLoadingMore(true);
    try {
      const path = nextUrl.replace(/^https?:\/\/[^/]+\/api/, "");
      const res = await client.get(path);
      setSessions((prev) => [...prev, ...res.data.results]);
      setNextUrl(res.data.next);
    } catch (e) {
      Alert.alert("Unable to Load More", getErrorMessage(e));
    }
    setLoadingMore(false);
  };

  const toggleExpand = async (session) => {
    if (expandedId === session.id) {
      setExpandedId(null);
      return;
    }
    setExpandedId(session.id);
    if (!rosterCache[session.id]) {
      setLoadingRoster(session.id);
      try {
        const res = await client.get(`/admin/attendance/sessions/${session.id}/`);
        setRosterCache((prev) => ({ ...prev, [session.id]: res.data }));
      } catch (e) {
        Alert.alert("Unable to Load Roster", getErrorMessage(e));
        setExpandedId(null);
      }
      setLoadingRoster(null);
    }
  };

  if (loading) return <ActivityIndicator style={styles.tabLoading} color={colors.primary} />;

  if (error) {
    return (
      <View style={styles.tabContainer}>
        <EmptyState title="Unable to Load Attendance" message={error} />
        <Button title="Retry" onPress={fetchSessions} variant="outline" />
      </View>
    );
  }

  return (
    <FlatList
      style={styles.tabContainer}
      data={sessions}
      keyExtractor={(item) => item.id.toString()}
      ListHeaderComponent={
        <View>
          {summary && (
            <View style={styles.statGrid}>
              <StatCard label="Total Sessions" value={summary.total_sessions} />
              <StatCard label="Active" value={summary.active_sessions} />
              <StatCard label="Completed" value={summary.completed_sessions} />
              <StatCard label="Present" value={summary.total_present} />
              <StatCard label="Flagged" value={summary.total_flagged} />
              <StatCard label="Absent" value={summary.total_absent} />
            </View>
          )}

          <Input
            placeholder="Search course or faculty..."
            value={search}
            onChangeText={setSearch}
            onSubmitEditing={fetchSessions}
            autoCapitalize="none"
            style={styles.searchInput}
          />

          <View style={styles.chipRow}>
            {["ALL", "ACTIVE", "CLOSED"].map((s) => {
              const isSelected = statusFilter === s;
              return (
                <Pressable
                  key={s}
                  onPress={() => setStatusFilter(s)}
                  style={[styles.filterChip, isSelected && styles.chipSelected]}
                >
                  <Text style={[styles.chipText, isSelected && styles.chipTextSelected]}>
                    {s === "ALL" ? "All" : s === "ACTIVE" ? "Active" : "Closed"}
                  </Text>
                </Pressable>
              );
            })}
          </View>

          {/* Export & Sync — previously dead code (handlers + state
              existed above but were never rendered). Now wired in. */}
          <Text style={styles.sectionTitle}>Export & Sync</Text>
          <Card>
            <Button
              title={syncing ? "Syncing..." : "Sync Attendance Files"}
              onPress={handleSync}
              disabled={syncing}
              loading={syncing}
              variant="outline"
              style={styles.exportBtn}
            />

            <Button
              title={downloadingExcel ? "Downloading..." : "Download Master Excel"}
              onPress={handleDownloadExcel}
              disabled={downloadingExcel}
              loading={downloadingExcel}
              variant="outline"
              style={styles.exportBtn}
            />

            <Text style={styles.hint}>Select a course to download its CSV</Text>
            <FlatList
              data={exportCourses}
              horizontal
              showsHorizontalScrollIndicator={false}
              keyExtractor={(item) => item.id.toString()}
              style={styles.chipRow}
              renderItem={({ item }) => {
                const isSelected = selectedExportCourse?.id === item.id;
                return (
                  <Pressable
                    onPress={() => setSelectedExportCourse(isSelected ? null : item)}
                    style={[styles.chip, isSelected && styles.chipSelected]}
                  >
                    <Text style={[styles.chipText, isSelected && styles.chipTextSelected]}>{item.code}</Text>
                  </Pressable>
                );
              }}
              ListEmptyComponent={<Text style={styles.emptyText}>No courses available.</Text>}
            />

            <Button
              title={downloadingCsv ? "Downloading..." : "Download Course CSV"}
              onPress={handleDownloadCsv}
              disabled={downloadingCsv || !selectedExportCourse}
              loading={downloadingCsv}
              variant="outline"
              style={styles.exportBtn}
            />
          </Card>

          <Text style={styles.sectionTitle}>Sessions</Text>
        </View>
      }
      renderItem={({ item }) => {
        const isExpanded = expandedId === item.id;
        const detail = rosterCache[item.id];
        return (
          <Card style={styles.sessionCard} noPadding={false}>
            <Pressable onPress={() => toggleExpand(item)}>
              <View style={styles.sessionHeaderRow}>
                <View style={{ flex: 1 }}>
                  <Text style={styles.listRowTitle}>{item.course_code} — {item.course_name}</Text>
                  <Text style={styles.listRowSub}>
                    {item.faculty_name} · {item.classroom_name} · {item.date}
                  </Text>
                  <Text style={styles.listRowSub}>
                    {item.start_time ? new Date(item.start_time).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) : ""}
                    {item.end_time ? ` – ${new Date(item.end_time).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}` : ""}
                  </Text>
                </View>
                <View style={{ alignItems: "flex-end" }}>
                  <Text style={[styles.sessionStatusTag, item.is_active ? styles.activeTag : styles.closedTag]}>
                    {item.is_active ? "ACTIVE" : "CLOSED"}
                  </Text>
                  <Text style={styles.sessionCounts}>
                    {item.present}P / {item.flagged}F / {item.absent}A
                  </Text>
                </View>
              </View>
            </Pressable>

            {isExpanded && (
              <View style={styles.rosterExpanded}>
                {loadingRoster === item.id ? (
                  <ActivityIndicator color={colors.primary} />
                ) : detail ? (
                  <>
                    <Text style={styles.rosterPercentage}>
                      {detail.attendance_percentage}% attendance (present + flagged)
                    </Text>
                    {detail.roster.map((r) => (
                      <View key={r.student_id} style={styles.rosterRow}>
                        <Text style={styles.rosterName}>{r.student_name}</Text>
                        <View style={styles.rosterRight}>
                          <StatusBadge status={r.status} />
                          {r.source && <Text style={styles.sourceTag}>{r.source}</Text>}
                          {r.distance_meters !== null && r.distance_meters !== undefined && (
                            <Text style={styles.sourceTag}>{Math.round(r.distance_meters)}m</Text>
                          )}
                        </View>
                      </View>
                    ))}
                  </>
                ) : null}
              </View>
            )}
          </Card>
        );
      }}
      ListFooterComponent={
        nextUrl ? (
          <Button
            title={loadingMore ? "Loading..." : "Load More"}
            onPress={handleLoadMore}
            disabled={loadingMore}
            variant="outline"
            style={styles.loadMoreBtn}
          />
        ) : null
      }
      ListEmptyComponent={
        <EmptyState
          title="No Attendance Sessions"
          message={search || statusFilter !== "ALL" ? "No sessions match your filters." : "No attendance sessions have been recorded yet."}
        />
      }
    />
  );
}

const styles = StyleSheet.create({
  tabRow: {
    flexDirection: "row",
    flexWrap: "wrap",
    marginBottom: spacing.sm,
  },
  tab: {
    paddingVertical: spacing.sm,
    paddingHorizontal: spacing.sm,
    alignItems: "center",
    borderBottomWidth: 2,
    borderBottomColor: colors.border,
  },
  tabActive: {
    borderBottomColor: colors.roleAdmin,
  },
  tabText: {
    ...typography.caption,
    color: colors.textSecondary,
  },
  tabTextActive: {
    color: colors.roleAdmin,
    fontWeight: "600",
  },
  tabBody: {
    flex: 1,
  },
  tabContainer: {
    flex: 1,
  },
  tabLoading: {
    marginTop: spacing.lg,
  },
  sectionTitle: {
    ...typography.h3,
    color: colors.textPrimary,
    marginTop: spacing.md,
    marginBottom: spacing.sm,
  },
  hint: {
    ...typography.caption,
    color: colors.textSecondary,
    marginBottom: spacing.xs / 2,
  },
  addBtn: {
    marginBottom: spacing.sm,
  },
  exportBtn: {
    marginBottom: spacing.sm,
  },
  smallBtn: {
    minHeight: 36,
    paddingHorizontal: spacing.sm,
    marginLeft: spacing.sm,
  },
  listRow: {
    marginBottom: spacing.sm,
  },
  studentRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: spacing.sm,
  },
  inactiveTag: {
    ...typography.caption,
    color: colors.textDisabled,
    fontStyle: "italic",
  },
  listRowTitle: {
    ...typography.bodyBold,
    color: colors.textPrimary,
  },
  listRowSub: {
    ...typography.caption,
    color: colors.textSecondary,
    marginTop: 2,
  },
  emptyText: {
    ...typography.body,
    color: colors.textSecondary,
  },
  logoutBtn: {
    marginTop: spacing.md,
  },
  greeting: {
    ...typography.h1,
    fontSize: 24,
    color: colors.textPrimary,
    marginTop: spacing.sm,
  },
  greetingSub: {
    ...typography.body,
    color: colors.textSecondary,
    marginTop: spacing.xs / 2,
    marginBottom: spacing.md,
  },
  sectionLoading: {
    marginVertical: spacing.lg,
  },
  sectionErrorText: {
    ...typography.body,
    color: colors.error,
  },
  statGrid: {
    flexDirection: "row",
    flexWrap: "wrap",
    justifyContent: "space-between",
  },
  statGridSecondary: {
    flexDirection: "row",
    flexWrap: "wrap",
    justifyContent: "space-between",
    marginBottom: spacing.sm,
  },
  statCard: {
    width: "48%",
    alignItems: "center",
    paddingVertical: spacing.md,
    marginBottom: spacing.sm,
  },
  statCardSmall: {
    width: "31%",
    paddingVertical: spacing.sm,
  },
  statIcon: {
    marginBottom: spacing.xs / 2,
  },
  statValue: {
    ...typography.h2,
    color: colors.roleAdmin,
    fontWeight: "700",
  },
  statValueSmall: {
    ...typography.h3,
  },
  statLabel: {
    ...typography.caption,
    color: colors.textSecondary,
    marginTop: spacing.xs / 2,
    textAlign: "center",
  },
  overallPercentage: {
    ...typography.h1,
    fontSize: 36,
    color: colors.present,
    textAlign: "center",
  },
  overallSub: {
    ...typography.caption,
    color: colors.textSecondary,
    textAlign: "center",
    marginBottom: spacing.md,
  },
  barRow: {
    flexDirection: "row",
    alignItems: "center",
    marginBottom: spacing.sm,
  },
  barLabel: {
    ...typography.caption,
    color: colors.textPrimary,
    width: 60,
  },
  barTrack: {
    flex: 1,
    height: 8,
    borderRadius: radius.pill,
    backgroundColor: colors.border,
    marginHorizontal: spacing.sm,
    overflow: "hidden",
  },
  barFill: {
    height: "100%",
    borderRadius: radius.pill,
  },
  barPercentage: {
    ...typography.caption,
    color: colors.textSecondary,
    width: 36,
    textAlign: "right",
  },
  activeSessionCard: {
    marginBottom: spacing.sm,
  },
  liveRow: {
    flexDirection: "row",
    alignItems: "center",
    marginBottom: spacing.xs,
  },
  liveDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: colors.error,
    marginRight: spacing.xs,
  },
  liveLabel: {
    ...typography.label,
    color: colors.error,
  },
  sessionCounts: {
    ...typography.caption,
    color: colors.textSecondary,
    marginTop: spacing.xs,
  },
  activityRow: {
    flexDirection: "row",
    alignItems: "flex-start",
    paddingVertical: spacing.sm,
  },
  activityRowBorder: {
    borderBottomWidth: 1,
    borderBottomColor: colors.border,
  },
  activityDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    marginTop: 6,
    marginRight: spacing.sm,
  },
  activityText: {
    ...typography.body,
    color: colors.textPrimary,
  },
  activitySub: {
    ...typography.caption,
    color: colors.textSecondary,
    marginTop: 2,
  },
  lowAttendanceRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: spacing.sm,
  },
  lowPercentage: {
    ...typography.bodyBold,
    color: colors.flagged,
  },
  searchInput: {
    marginBottom: spacing.sm,
  },
  chipRow: {
    marginBottom: spacing.sm,
  },
  chip: {
    paddingVertical: spacing.sm,
    paddingHorizontal: spacing.md,
    borderRadius: radius.pill,
    borderWidth: 1.5,
    borderColor: colors.border,
    backgroundColor: colors.surface,
    marginRight: spacing.sm,
  },
  chipSelected: {
    backgroundColor: colors.roleAdmin,
    borderColor: colors.roleAdmin,
  },
  chipText: {
    ...typography.caption,
    color: colors.textPrimary,
  },
  chipTextSelected: {
    color: colors.surface,
    fontWeight: "600",
  },
  enrollmentRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
  },
  filterChip: {
    paddingVertical: spacing.sm,
    paddingHorizontal: spacing.md,
    borderRadius: radius.pill,
    borderWidth: 1.5,
    borderColor: colors.border,
    backgroundColor: colors.surface,
    marginRight: spacing.sm,
  },
  sessionCard: {
    marginBottom: spacing.sm,
  },
  sessionHeaderRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "flex-start",
  },
  sessionStatusTag: {
    ...typography.label,
    paddingVertical: 2,
    paddingHorizontal: spacing.sm,
    borderRadius: radius.pill,
    overflow: "hidden",
  },
  activeTag: {
    backgroundColor: colors.presentBg,
    color: colors.present,
  },
  closedTag: {
    backgroundColor: colors.border,
    color: colors.textSecondary,
  },
  rosterExpanded: {
    marginTop: spacing.md,
    paddingTop: spacing.md,
    borderTopWidth: 1,
    borderTopColor: colors.border,
  },
  rosterPercentage: {
    ...typography.bodyBold,
    color: colors.textPrimary,
    marginBottom: spacing.sm,
  },
  rosterRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    paddingVertical: spacing.xs,
  },
  rosterName: {
    ...typography.body,
    color: colors.textPrimary,
    flex: 1,
  },
  rosterRight: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.xs,
  },
  sourceTag: {
    ...typography.caption,
    color: colors.textSecondary,
  },
  loadMoreBtn: {
    marginVertical: spacing.md,
  },
});