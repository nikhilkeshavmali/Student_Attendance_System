import { NavigationContainer } from "@react-navigation/native";
import { createNativeStackNavigator } from "@react-navigation/native-stack";
import LoginScreen from "../screens/LoginScreen";
import HomeScreen from "../screens/HomeScreen";
import ProfileScreen from '../screens/ProfileScreen';
import StudentHomeScreen from "../screens/student/StudentHomeScreen";
import FacultyHomeScreen from "../screens/faculty/FacultyHomeScreen";
import AdminHomeScreen from "../screens/admin/AdminHomeScreen";
import AttendanceHistoryScreen from "../screens/student/AttendanceHistoryScreen";

const Stack = createNativeStackNavigator();

export default function AppNavigator() {
  return (
    <NavigationContainer>
      <Stack.Navigator
        initialRouteName="Login"
        screenOptions={{ headerShown: false }}
      >
        <Stack.Screen name="Login" component={LoginScreen} />
        <Stack.Screen name="Home" component={HomeScreen} />
        <Stack.Screen name="Profile" component={ProfileScreen} />
        <Stack.Screen name="StudentHome" component={StudentHomeScreen} />
        <Stack.Screen name="FacultyHome" component={FacultyHomeScreen} />
        <Stack.Screen name="AdminHome" component={AdminHomeScreen} />
        <Stack.Screen
          name="AttendanceHistory"
          component={AttendanceHistoryScreen}
        />
      </Stack.Navigator>
    </NavigationContainer>
  );
}
