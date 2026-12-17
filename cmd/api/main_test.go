package main

import (
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestHealth(t *testing.T) {
	req := httptest.NewRequest(http.MethodGet, "/health", nil)
	rec := httptest.NewRecorder()
	newMux("missing.json").ServeHTTP(rec, req)
	if rec.Code != http.StatusOK || !strings.Contains(rec.Body.String(), `"status":"ok"`) {
		t.Fatalf("health failed: %d %s", rec.Code, rec.Body.String())
	}
}

func TestAlerts(t *testing.T) {
	path := filepath.Join(t.TempDir(), "alerts.json")
	if err := os.WriteFile(path, []byte(`{"asset":"PLC-LAB-01","synthetic_data":true,"readings":180,"alerts":[{"minute":105,"severity":"high"}]}`), 0o644); err != nil {
		t.Fatal(err)
	}
	req := httptest.NewRequest(http.MethodGet, "/alerts", nil)
	rec := httptest.NewRecorder()
	newMux(path).ServeHTTP(rec, req)
	if rec.Code != http.StatusOK || !strings.Contains(rec.Body.String(), `"severity":"high"`) {
		t.Fatalf("alerts failed: %d %s", rec.Code, rec.Body.String())
	}
}

func TestReadings(t *testing.T) {
	path := filepath.Join(t.TempDir(), "readings.json")
	if err := os.WriteFile(path, []byte(`{"asset":"PLC-LAB-01","synthetic_data":true,"readings":[{"minute":1,"pressure_bar":5.2}]}`), 0o644); err != nil {
		t.Fatal(err)
	}
	t.Setenv("READINGS_PATH", path)
	req := httptest.NewRequest(http.MethodGet, "/readings", nil)
	rec := httptest.NewRecorder()
	newMux("missing.json").ServeHTTP(rec, req)
	if rec.Code != http.StatusOK || !strings.Contains(rec.Body.String(), `"pressure_bar":5.2`) {
		t.Fatalf("readings failed: %d %s", rec.Code, rec.Body.String())
	}
}
