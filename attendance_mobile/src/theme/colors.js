// theme/colors.js
// Core palette for the Student Attendance System.
// Deep indigo reads as institutional/trustworthy; the status colors map
// directly to PRESENT / FLAGGED / ABSENT so they're consistent everywhere.

export const colors = {
  // Brand
  primary: '#3730A3',        // deep indigo — headers, primary buttons, active states
  primaryDark: '#272166',    // pressed states, headers on dark backgrounds
  primaryLight: '#E0E1F9',   // selected rows, subtle highlights, chip backgrounds

  // Neutrals
  background: '#F7F7FB',     // screen background
  surface: '#FFFFFF',        // cards, inputs, modals
  border: '#E4E4EC',         // dividers, input borders
  textPrimary: '#1C1B2E',    // main text
  textSecondary: '#6B6B80',  // captions, helper text
  textDisabled: '#B0B0C0',

  // Status (attendance-specific — use these everywhere a status is shown)
  present: '#1E9E5A',        // green
  presentBg: '#E3F7EC',
  flagged: '#D97706',        // amber
  flaggedBg: '#FDF1DF',
  absent: '#DC2626',         // red
  absentBg: '#FBE7E7',

  // Feedback
  success: '#1E9E5A',
  warning: '#D97706',
  error: '#DC2626',
  info: '#2563EB',

  // Roles (optional — small color accents to distinguish role-specific screens)
  roleStudent: '#3730A3',
  roleFaculty: '#0F766E',
  roleAdmin: '#9A3412',
};

export default colors;