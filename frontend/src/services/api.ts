import axios from "axios";

export const API_BASE_URL = "http://127.0.0.1:8000";

export const api = axios.create({
  baseURL: API_BASE_URL,
});

export function setAuthToken(token: string) {
  localStorage.setItem("access_token", token);
  api.defaults.headers.common.Authorization = `Bearer ${token}`;
}

export function clearAuthToken() {
  localStorage.removeItem("access_token");
  delete api.defaults.headers.common.Authorization;
}

export function getAuthToken(): string | null {
  return localStorage.getItem("access_token");
}

const token = getAuthToken();

if (token) {
  api.defaults.headers.common.Authorization = `Bearer ${token}`;
}