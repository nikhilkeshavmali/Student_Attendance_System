//import { useState } from "react";
//import { View, Text, StyleSheet } from "react-native";
//import AsyncStorage from "@react-native-async-storage/async-storage";
//import client from "../api/client";
//
//import Screen from "../components/Screen";
//import Input from "../components/Input";
//import Button from "../components/Button";
//import { colors, typography, spacing } from "../theme";
//
//export default function LoginScreen({ navigation }) {
//  const [username, setUsername] = useState("");
//  const [password, setPassword] = useState("");
//  const [error, setError] = useState("");
//  const [loading, setLoading] = useState(false);
//
//  const handleLogin = async () => {
//    setError("");
//    setLoading(true);
//    try {
//      const res = await client.post("api/token/", { username, password });
//      await AsyncStorage.setItem("access_token", res.data.access);
//      await AsyncStorage.setItem("refresh_token", res.data.refresh);
//
//      const me = await client.get("/accounts/me/");
//      if (me.data.role === "STUDENT") {
//        navigation.replace("StudentHome");
//      } else if (me.data.role === "FACULTY") {
//        navigation.replace("FacultyHome");
//      } else if (me.data.role === "ADMIN") {
//        navigation.replace("AdminHome");
//      } else {
//        navigation.replace("Home");
//      }
//    } catch (e) {
//      console.log("LOGIN ERROR:", JSON.stringify(e.response?.data), e.message);
//      setError(
//        JSON.stringify(e.response?.data) ||
//          e.message ||
//          "Invalid username or password",
//      );
//    }
//    setLoading(false);
//  };
//
//  return (
//    <Screen style={styles.container}>
//      <View style={styles.header}>
//        <Text style={styles.title}>Attendance System</Text>
//        <Text style={styles.subtitle}>Sign in to continue</Text>
//      </View>
//
//      <Input
//        label="Username"
//        placeholder="Enter your username"
//        value={username}
//        onChangeText={setUsername}
//        autoCapitalize="none"
//      />
//      <Input
//        label="Password"
//        placeholder="Enter your password"
//        value={password}
//        onChangeText={setPassword}
//        secureTextEntry
//      />
//
//      {error ? <Text style={styles.error}>{error}</Text> : null}
//
//      <Button
//        title={loading ? "Logging in..." : "Log in"}
//        onPress={handleLogin}
//        disabled={loading}
//        loading={loading}
//        style={styles.loginButton}
//      />
//    </Screen>
//  );
//}
//
//const styles = StyleSheet.create({
//  container: {
//    justifyContent: "center",
//  },
//  header: {
//    marginBottom: spacing.xl,
//    alignItems: "center",
//  },
//  title: {
//    ...typography.h1,
//    color: colors.textPrimary,
//    textAlign: "center",
//  },
//  subtitle: {
//    ...typography.body,
//    color: colors.textSecondary,
//    marginTop: spacing.xs,
//    textAlign: "center",
//  },
//  error: {
//    ...typography.caption,
//    color: colors.error,
//    marginBottom: spacing.sm,
//  },
//  loginButton: {
//    marginTop: spacing.sm,
//  },
//});

import { useState } from "react";
import { View, Text, StyleSheet } from "react-native";
import AsyncStorage from "@react-native-async-storage/async-storage";
import client from "../api/client";

import Screen from "../components/Screen";
import Input from "../components/Input";
import Button from "../components/Button";
import { colors, typography, spacing } from "../theme";
import { getErrorMessage } from "../utils/errorMessage";

export default function LoginScreen({ navigation }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleLogin = async () => {
    setError("");
    setLoading(true);
    try {
      const res = await client.post("api/token/", { username, password });
      await AsyncStorage.setItem("access_token", res.data.access);
      await AsyncStorage.setItem("refresh_token", res.data.refresh);

      const me = await client.get("/accounts/me/");
      if (me.data.role === "STUDENT") {
        navigation.replace("StudentHome");
      } else if (me.data.role === "FACULTY") {
        navigation.replace("FacultyHome");
      } else if (me.data.role === "ADMIN") {
        navigation.replace("AdminHome");
      } else {
        navigation.replace("Home");
      }
    } catch (e) {
      console.log("LOGIN ERROR:", JSON.stringify(e.response?.data), e.message);
      // getErrorMessage's 401 case assumes an expired session on an
      // already-authenticated screen ("log in again") — wrong wording
      // for a login failure itself, so that one case is handled here
      // instead of via the shared helper.
      if (e.response?.status === 401) {
        setError("Invalid username or password.");
      } else {
        setError(getErrorMessage(e));
      }
    }
    setLoading(false);
  };

  return (
    <Screen style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>Attendance System</Text>
        <Text style={styles.subtitle}>Sign in to continue</Text>
      </View>

      <Input
        label="Username"
        placeholder="Enter your username"
        value={username}
        onChangeText={setUsername}
        autoCapitalize="none"
      />
      <Input
        label="Password"
        placeholder="Enter your password"
        value={password}
        onChangeText={setPassword}
        secureTextEntry
      />

      {error ? <Text style={styles.error}>{error}</Text> : null}

      <Button
        title={loading ? "Logging in..." : "Log in"}
        onPress={handleLogin}
        disabled={loading}
        loading={loading}
        style={styles.loginButton}
      />
    </Screen>
  );
}

const styles = StyleSheet.create({
  container: {
    justifyContent: "center",
  },
  header: {
    marginBottom: spacing.xl,
    alignItems: "center",
  },
  title: {
    ...typography.h1,
    color: colors.textPrimary,
    textAlign: "center",
  },
  subtitle: {
    ...typography.body,
    color: colors.textSecondary,
    marginTop: spacing.xs,
    textAlign: "center",
  },
  error: {
    ...typography.caption,
    color: colors.error,
    marginBottom: spacing.sm,
  },
  loginButton: {
    marginTop: spacing.sm,
  },
});