// theme/typography.js
// Type scale. Uses the system font by default so there are zero extra
// dependencies. If you want a custom font (e.g. Inter or Poppins — both
// read well for education/institutional apps), see the note at the bottom.

export const typography = {
  fontFamily: undefined, // undefined = platform default (San Francisco / Roboto)

  h1: { fontSize: 28, fontWeight: '700', lineHeight: 34 },
  h2: { fontSize: 22, fontWeight: '700', lineHeight: 28 },
  h3: { fontSize: 18, fontWeight: '600', lineHeight: 24 },
  body: { fontSize: 15, fontWeight: '400', lineHeight: 22 },
  bodyBold: { fontSize: 15, fontWeight: '600', lineHeight: 22 },
  caption: { fontSize: 13, fontWeight: '400', lineHeight: 18 },
  button: { fontSize: 15, fontWeight: '600', lineHeight: 20 },
  label: { fontSize: 12, fontWeight: '600', lineHeight: 16, letterSpacing: 0.4 },
};

export default typography;

/*
  OPTIONAL — custom font upgrade:

  npx expo install expo-font @expo-google-fonts/inter

  // In App.js, before rendering the app:
  import { useFonts, Inter_400Regular, Inter_600SemiBold, Inter_700Bold } from '@expo-google-fonts/inter';

  const [fontsLoaded] = useFonts({ Inter_400Regular, Inter_600SemiBold, Inter_700Bold });
  if (!fontsLoaded) return null; // or a splash/loading screen

  // Then set fontFamily: 'Inter_400Regular' (etc.) above.
*/