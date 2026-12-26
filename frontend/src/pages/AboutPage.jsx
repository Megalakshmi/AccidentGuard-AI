import { PageHeader } from '../components/UI'

export default function AboutPage() {
  return (
    <div className="space-y-6 max-w-4xl">
      <PageHeader
        title="About AccidentGuard AI"
        subtitle="Intelligent Road Accident Risk Prediction and Hotspot Detection System for India."
      />

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6 space-y-2">
          <h3 className="text-base font-semibold text-slate-100">Project Objective</h3>
          <p className="text-sm text-slate-300 leading-relaxed">
            AccidentGuard AI provides data-driven road safety analytics, highway chainage-based hotspot
            detection (DBSCAN &amp; K-Means), and explainable crash severity classification (Random Forest,
            XGBoost, Decision Tree + SHAP) using genuine Indian datasets.
          </p>
        </div>

        <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6 space-y-2">
          <h3 className="text-base font-semibold text-slate-100">Genuine Dataset Sources</h3>
          <ul className="text-sm text-slate-300 space-y-1 list-disc list-inside">
            <li>Chennai Road Crashes (1998–2025)</li>
            <li>Tamil Nadu Road Crashes (1993–2025)</li>
            <li>India State-wise &amp; City-wise Road Accidents (2020–2024)</li>
            <li>India Road Accidents by Collision Type (2023–2024)</li>
            <li>Highway Crash-Level Dataset (ETP_4_New_Data_Accidents.csv)</li>
          </ul>
        </div>

        <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6 space-y-2">
          <h3 className="text-base font-semibold text-slate-100">Technology Stack</h3>
          <p className="text-sm text-slate-300 leading-relaxed">
            React, Vite, Tailwind CSS, Recharts, Leaflet, Lucide React, Python, FastAPI, SQLAlchemy,
            SQLite, Scikit-learn, XGBoost, Pandas, Joblib, and SHAP.
          </p>
        </div>

        <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6 space-y-2">
          <h3 className="text-base font-semibold text-slate-100">Known Limitations</h3>
          <p className="text-sm text-slate-300 leading-relaxed">
            The highway dataset records chainage (km) rather than GPS coordinates, so hotspot detection
            operates on 1D highway corridors. Segment risk scores reflect historical frequency, not
            calibrated accident occurrence probabilities.
          </p>
        </div>
      </div>
    </div>
  )
}
