export type SosStatus = "ACTIVE" | "ACKNOWLEDGED" | "RESOLVED";
export type SosRequest = {
  id: number;
  version: number;
  request_id: string;
  resident_name: string;
  phone: string;
  barangay: string;
  location: string;
  message: string;
  latitude: number | null;
  longitude: number | null;
  location_source: "gps" | "manual" | "redacted";
  accuracy_m: number | null;
  location_recorded_at: string | null;
  practice: boolean;
  status: SosStatus;
  created_at: string;
  acknowledged_by_name: string | null;
  acknowledged_at: string | null;
  resolved_by_name: string | null;
  resolved_at: string | null;
  resolution_note: string | null;
  officer_ready_confirmed?: boolean;
  officer_ready_confirmed_by?: string | null;
  officer_ready_confirmed_at?: string | null;
  has_response_drill?: boolean;
};
export function sosOfficerReady(item:Pick<SosRequest,'officer_ready_confirmed'|'officer_ready_confirmed_by'|'officer_ready_confirmed_at'>) {
  return item.officer_ready_confirmed===true && Boolean(item.officer_ready_confirmed_by) && Boolean(item.officer_ready_confirmed_at);
}
export function sosStatusLabel(item:Pick<SosRequest,'status'|'officer_ready_confirmed'|'officer_ready_confirmed_by'|'officer_ready_confirmed_at'>) {
  return item.status==='RESOLVED'?'Resolved':sosOfficerReady(item)?'Approved':item.status==='ACKNOWLEDGED'?'Under review':'Pending';
}
export type SosPage = { items: SosRequest[]; total: number; counts: Record<SosStatus, number> };
export function sosTime(value: string | null) {
  return value ? new Date(value).toLocaleString("en-PH", { month: "short", day: "numeric", year: "numeric", hour: "2-digit", minute: "2-digit", second: "2-digit", timeZone: "Asia/Manila" }) : "—";
}
