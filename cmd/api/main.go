// Command api serves synthetic OT anomaly alerts for the demo dashboard.
//
// It reads data/alerts.json produced by src/demo.py. All data is synthetic;
// this service never connects to a real OT system.
package main

import (
	"encoding/json"
	"log"
	"net/http"
	"os"
)

type alertFile struct {
	Asset         string          `json:"asset"`
	SyntheticData bool            `json:"synthetic_data"`
	Readings      int             `json:"readings"`
	Alerts        json.RawMessage `json:"alerts"`
}

func loadAlerts(path string) alertFile {
	data, err := os.ReadFile(path)
	if err != nil {
		return alertFile{Asset: "PLC-LAB-01", SyntheticData: true, Alerts: json.RawMessage("[]")}
	}
	var parsed alertFile
	if err := json.Unmarshal(data, &parsed); err != nil {
		return alertFile{Asset: "PLC-LAB-01", SyntheticData: true, Alerts: json.RawMessage("[]")}
	}
	if len(parsed.Alerts) == 0 {
		parsed.Alerts = json.RawMessage("[]")
	}
	return parsed
}

func writeJSON(w http.ResponseWriter, value any) {
	w.Header().Set("Content-Type", "application/json")
	w.Header().Set("Access-Control-Allow-Origin", "*")
	_ = json.NewEncoder(w).Encode(value)
}

func newMux(alertsPath string) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("/health", func(w http.ResponseWriter, r *http.Request) {
		writeJSON(w, map[string]any{"status": "ok", "synthetic_data": true})
	})
	mux.HandleFunc("/assets", func(w http.ResponseWriter, r *http.Request) {
		writeJSON(w, []map[string]any{{
			"id": "PLC-LAB-01", "type": "PLC (lab simulator)",
			"zone": "Level 1 lab", "synthetic_data": true,
		}})
	})
	mux.HandleFunc("/alerts", func(w http.ResponseWriter, r *http.Request) {
		writeJSON(w, loadAlerts(alertsPath))
	})
	return mux
}

func main() {
	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}
	alertsPath := os.Getenv("ALERTS_PATH")
	if alertsPath == "" {
		alertsPath = "data/alerts.json"
	}
	log.Printf("OT AI demo API listening on :%s (synthetic data only)", port)
	log.Fatal(http.ListenAndServe(":"+port, newMux(alertsPath)))
}
