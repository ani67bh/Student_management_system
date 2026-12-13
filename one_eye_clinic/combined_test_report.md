# One Eye Clinic — Combined Test Report

**Generated:** 2026-12-12 18:32:57  
**Result:** ✅ ALL TESTS PASSED

## Summary

| Suite | Passed | Failed | Total |
|-------|--------|--------|-------|
| **Overall** | **107** | **0** | **107** |
| Backend (pytest) | 69 | 0 | 69 |
| Frontend (Vitest) | 38 | 0 | 38 |

---

## Backend Tests — pytest · 135.9s · 69 tests

| Suite | Test | Status | Duration |
|-------|------|--------|----------|
| `test_appointments` | test_patient_can_book_appointment | ✅ PASSED | 0.000s |
| `test_appointments` | test_double_booking_prevented | ✅ PASSED | 0.000s |
| `test_appointments` | test_slot_becomes_unavailable_after_booking | ✅ PASSED | 0.000s |
| `test_appointments` | test_patient_can_see_own_appointments | ✅ PASSED | 0.000s |
| `test_appointments` | test_patient_cannot_see_others_appointments | ✅ PASSED | 0.000s |
| `test_appointments` | test_patient_can_cancel_outside_cutoff | ✅ PASSED | 0.000s |
| `test_appointments` | test_slot_freed_after_cancellation | ✅ PASSED | 0.000s |
| `test_appointments` | test_staff_can_book_for_patient | ✅ PASSED | 0.000s |
| `test_appointments` | test_staff_missing_patient_id_returns_422 | ✅ PASSED | 0.000s |
| `test_appointments` | test_doctor_can_complete_own_appointment | ✅ PASSED | 0.000s |
| `test_appointments` | test_cannot_cancel_completed_appointment | ✅ PASSED | 0.000s |
| `test_appointments` | test_patient_cannot_complete_appointment | ✅ PASSED | 0.000s |
| `test_appointments` | test_staff_sees_all_appointments | ✅ PASSED | 0.000s |
| `test_appointments` | test_booking_nonexistent_slot_returns_404 | ✅ PASSED | 0.000s |
| `test_auth` | test_patient_self_register | ✅ PASSED | 0.000s |
| `test_auth` | test_register_duplicate_email | ✅ PASSED | 0.000s |
| `test_auth` | test_register_short_password | ✅ PASSED | 0.000s |
| `test_auth` | test_register_invalid_contact_number | ✅ PASSED | 0.000s |
| `test_auth` | test_register_future_dob | ✅ PASSED | 0.000s |
| `test_auth` | test_login_staff | ✅ PASSED | 0.000s |
| `test_auth` | test_login_doctor | ✅ PASSED | 0.000s |
| `test_auth` | test_login_invalid_password | ✅ PASSED | 0.000s |
| `test_auth` | test_login_unknown_email | ✅ PASSED | 0.000s |
| `test_auth` | test_me_returns_current_user | ✅ PASSED | 0.000s |
| `test_auth` | test_me_requires_auth | ✅ PASSED | 0.000s |
| `test_database` | TestUserModel::test_user_created_with_correct_fields | ✅ PASSED | 0.000s |
| `test_database` | TestUserModel::test_is_active_defaults_to_true | ✅ PASSED | 0.000s |
| `test_database` | TestUserModel::test_created_at_auto_set | ✅ PASSED | 0.000s |
| `test_database` | TestUserModel::test_email_uniqueness_enforced | ✅ PASSED | 0.000s |
| `test_database` | TestUserModel::test_duplicate_email_different_roles_still_rejected | ✅ PASSED | 0.000s |
| `test_database` | TestPatientModel::test_patient_linked_to_user | ✅ PASSED | 0.000s |
| `test_database` | TestPatientModel::test_user_to_patient_backref | ✅ PASSED | 0.000s |
| `test_database` | TestPatientModel::test_patient_user_id_unique | ✅ PASSED | 0.000s |
| `test_database` | TestPatientModel::test_medical_notes_nullable | ✅ PASSED | 0.000s |
| `test_database` | TestDoctorModel::test_doctor_linked_to_user | ✅ PASSED | 0.000s |
| `test_database` | TestDoctorModel::test_doctor_has_empty_slots_initially | ✅ PASSED | 0.000s |
| `test_database` | TestDoctorModel::test_doctor_has_empty_appointments_initially | ✅ PASSED | 0.000s |
| `test_database` | TestStaffModel::test_staff_created_and_linked | ✅ PASSED | 0.000s |
| `test_database` | TestStaffModel::test_staff_user_id_unique | ✅ PASSED | 0.000s |
| `test_database` | TestTimeSlotModel::test_slot_is_available_by_default | ✅ PASSED | 0.000s |
| `test_database` | TestTimeSlotModel::test_slot_linked_to_doctor | ✅ PASSED | 0.000s |
| `test_database` | TestTimeSlotModel::test_duplicate_slot_raises_integrity_error | ✅ PASSED | 0.000s |
| `test_database` | TestTimeSlotModel::test_same_time_different_doctors_allowed | ✅ PASSED | 0.000s |
| `test_database` | TestTimeSlotModel::test_same_doctor_different_dates_allowed | ✅ PASSED | 0.000s |
| `test_database` | TestTimeSlotModel::test_same_doctor_same_date_different_times_allowed | ✅ PASSED | 0.000s |
| `test_database` | TestAppointmentModel::test_appointment_status_defaults_to_scheduled | ✅ PASSED | 0.000s |
| `test_database` | TestAppointmentModel::test_booked_at_auto_set | ✅ PASSED | 0.000s |
| `test_database` | TestAppointmentModel::test_cancelled_at_and_completed_at_null_by_default | ✅ PASSED | 0.000s |
| `test_database` | TestAppointmentModel::test_appointment_relationships_load | ✅ PASSED | 0.000s |
| `test_database` | TestAppointmentModel::test_one_appointment_per_slot_enforced | ✅ PASSED | 0.000s |
| `test_database` | TestAppointmentModel::test_status_transition_to_cancelled | ✅ PASSED | 0.000s |
| `test_database` | TestAppointmentModel::test_status_transition_to_completed | ✅ PASSED | 0.000s |
| `test_database` | TestAppointmentModel::test_patient_appointments_backref | ✅ PASSED | 0.000s |
| `test_database` | TestAppointmentModel::test_doctor_appointments_backref | ✅ PASSED | 0.000s |
| `test_patients` | test_staff_can_list_patients | ✅ PASSED | 0.000s |
| `test_patients` | test_staff_can_search_patients_by_name | ✅ PASSED | 0.000s |
| `test_patients` | test_patient_cannot_list_all_patients | ✅ PASSED | 0.000s |
| `test_patients` | test_staff_can_get_patient_by_id | ✅ PASSED | 0.000s |
| `test_patients` | test_staff_can_update_patient | ✅ PASSED | 0.000s |
| `test_patients` | test_doctor_cannot_update_patient | ✅ PASSED | 0.000s |
| `test_patients` | test_get_nonexistent_patient_returns_404 | ✅ PASSED | 0.000s |
| `test_slots` | test_staff_can_create_slots | ✅ PASSED | 0.000s |
| `test_slots` | test_duplicate_slots_are_skipped | ✅ PASSED | 0.000s |
| `test_slots` | test_cannot_create_slots_in_past | ✅ PASSED | 0.000s |
| `test_slots` | test_non_30min_boundary_rejected | ✅ PASSED | 0.000s |
| `test_slots` | test_patient_cannot_create_slots | ✅ PASSED | 0.000s |
| `test_slots` | test_staff_can_delete_available_slot | ✅ PASSED | 0.000s |
| `test_slots` | test_cannot_delete_booked_slot | ✅ PASSED | 0.000s |
| `test_slots` | test_get_slots_returns_all_for_date | ✅ PASSED | 0.000s |

---

## Frontend Tests — Vitest · 38 tests

| Suite | Test | Status | Duration |
|-------|------|--------|----------|
| `AppointmentCard` | shows cancel button for scheduled appointment (patient, outside cutoff) | ✅ PASSED | 564ms |
| `AppointmentCard` | hides cancel button for patient within 2-hour cutoff | ✅ PASSED | 8ms |
| `AppointmentCard` | shows cancel button for staff regardless of time | ✅ PASSED | 39ms |
| `AppointmentCard` | shows Mark Complete button for doctor on scheduled appointment | ✅ PASSED | 88ms |
| `AppointmentCard` | hides all action buttons on cancelled appointment | ✅ PASSED | 9ms |
| `AppointmentCard` | hides all action buttons on completed appointment | ✅ PASSED | 21ms |
| `AppointmentCard` | calls cancel API and refreshes on cancel click | ✅ PASSED | 69ms |
| `AppointmentCard` | calls complete API and refreshes on mark complete click | ✅ PASSED | 35ms |
| `AppointmentCard` | displays doctor name for patient role | ✅ PASSED | 9ms |
| `AppointmentCard` | displays patient name for staff role | ✅ PASSED | 16ms |
| `AppointmentCard` | shows SCHEDULED status badge | ✅ PASSED | 5ms |
| `AppointmentCard` | shows CANCELLED status badge | ✅ PASSED | 3ms |
| `AuthContext` | initial state is empty when localStorage is clear | ✅ PASSED | 86ms |
| `AuthContext` | login stores token and role | ✅ PASSED | 44ms |
| `AuthContext` | login persists token to localStorage | ✅ PASSED | 35ms |
| `AuthContext` | logout clears token and role | ✅ PASSED | 9ms |
| `AuthContext` | restores auth state from localStorage on mount | ✅ PASSED | 4ms |
| `Login` | renders email, password fields and sign-in button | ✅ PASSED | 552ms |
| `Login` | shows error message on invalid credentials | ✅ PASSED | 142ms |
| `Login` | stores token in localStorage on successful login | ✅ PASSED | 71ms |
| `Login` | button shows loading state while submitting | ✅ PASSED | 64ms |
| `Login` | shows register link | ✅ PASSED | 32ms |
| `ProtectedRoute` | renders children when authenticated with correct role | ✅ PASSED | 73ms |
| `ProtectedRoute` | redirects to login when not authenticated | ✅ PASSED | 10ms |
| `ProtectedRoute` | redirects to login when authenticated but wrong role | ✅ PASSED | 5ms |
| `ProtectedRoute` | allows staff role to access staff route | ✅ PASSED | 39ms |
| `Register` | renders all registration fields | ✅ PASSED | 334ms |
| `Register` | calls POST /auth/register with form data on submit | ✅ PASSED | 406ms |
| `Register` | shows error message when registration fails | ✅ PASSED | 59ms |
| `Register` | shows sign-in link | ✅ PASSED | 62ms |
| `SlotPicker` | shows loading state while fetching | ✅ PASSED | 134ms |
| `SlotPicker` | renders available and unavailable slots | ✅ PASSED | 153ms |
| `SlotPicker` | unavailable slot button is disabled | ✅ PASSED | 88ms |
| `SlotPicker` | calls onSelect with slot id when available slot is clicked | ✅ PASSED | 27ms |
| `SlotPicker` | does not call onSelect when unavailable slot is clicked | ✅ PASSED | 39ms |
| `SlotPicker` | shows empty message when no slots available | ✅ PASSED | 10ms |
| `SlotPicker` | fetches slots whenever doctorId or date changes | ✅ PASSED | 67ms |
| `SlotPicker` | selected slot has highlighted border style | ✅ PASSED | 17ms |

---
*Report generated by `generate_report.py`*