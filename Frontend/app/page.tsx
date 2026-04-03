"use client";

import { useEffect, useMemo, useState } from "react";
import toast, { Toaster } from "react-hot-toast";
type EmploymentType = "SALARIED" | "SELF_EMPLOYED";

type ApplicationSteps = 0 | 1 | 2 | 3 | 4;

interface FormData {
  fullName: string;
  pan: string;
  mobile: string;
  dob: string;
  employmentType: EmploymentType;
  monthlyIncome: string;
  loanAmount: string;
}

interface AdminApplication {
  id: string;
  full_name: string;
  status: string;
  loan_amount: number;
}

interface FormErrors {
  fullName?: string;
  pan?: string;
  mobile?: string;
  dob?: string;
  monthlyIncome?: string;
  loanAmount?: string;
}

const API_BASE = "http://127.0.0.1:8000/api";

export default function HomePage() {
  const [formData, setFormData] = useState<FormData>({
    fullName: "",
    pan: "",
    mobile: "",
    dob: "",
    employmentType: "SALARIED",
    monthlyIncome: "",
    loanAmount: "",
  });

  const [applicationId, setApplicationId] = useState<string>("");
  const [applicationStatus, setApplicationStatus] = useState<string>("DRAFT");
  const [currentStep, setCurrentStep] = useState<ApplicationSteps>(0);
  const [statusMessage, setStatusMessage] = useState<string>("Idle");
  const [stepMessages, setStepMessages] = useState<string[]>([]);
  const [eligibility, setEligibility] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string>("");
  const [formErrors, setFormErrors] = useState<FormErrors>({});

  const [stepsDone, setStepsDone] = useState({
    kyc: false,
    credit: false,
    eligibility: false,
  });

  const [adminApps, setAdminApps] = useState<AdminApplication[]>([]);
  const [adminLoading, setAdminLoading] = useState<boolean>(false);
  const [isDarkMode, setIsDarkMode] = useState<boolean>(false);

  useEffect(() => {
    const root = document.documentElement;
    if (isDarkMode) {
      root.classList.add("dark");
    } else {
      root.classList.remove("dark");
    }
  }, [isDarkMode]);

  const isFormFilled =
    formData.fullName.trim() !== "" &&
    formData.pan.trim() !== "" &&
    formData.mobile.trim() !== "" &&
    formData.dob.trim() !== "" &&
    formData.monthlyIncome.trim() !== "" &&
    formData.loanAmount.trim() !== "";

  const hasFormErrors = Object.values(formErrors).some((v) => Boolean(v));

  const stepIndicator = useMemo(
    () => [
      { id: 1, title: "Apply" },
      { id: 2, title: "KYC" },
      { id: 3, title: "Credit" },
      { id: 4, title: "Eligibility" },
    ],
    []
  );

  const validateField = (field: keyof FormData, value: string): string | undefined => {
    switch (field) {
      case "fullName":
        if (!value.trim()) return "Full Name is required.";
        return value.trim().length < 3 ? "Full Name should be at least 3 characters." : undefined;
      case "pan":
        if (!value.trim()) return "PAN is required.";
        const normalizedPan = value.trim().toUpperCase();
        if (normalizedPan === "PASSKYC000") return undefined;
        if (!/^[A-Z]{5}[0-9]{4}[A-Z]$/.test(normalizedPan)) return "PAN should match format AAAAA9999A.";
        return undefined;
      case "mobile":
        if (!value.trim()) return "Mobile is required.";
        if (!/^[0-9]{10}$/.test(value.trim())) return "Mobile should be 10 digits.";
        return undefined;
      case "dob":
        if (!value.trim()) return "DOB is required.";
        const birthDate = new Date(value);
        if (Number.isNaN(birthDate.getTime())) return "Enter a valid date.";
        const age = new Date().getFullYear() - birthDate.getFullYear();
        return age < 18 ? "Applicant must be at least 18 years old." : undefined;
      case "monthlyIncome":
        if (!value.trim()) return "Monthly Income is required.";
        if (Number(value) <= 0 || Number.isNaN(Number(value))) return "Monthly Income must be a positive number.";
        return undefined;
      case "loanAmount":
        if (!value.trim()) return "Loan Amount is required.";
        if (Number(value) <= 0 || Number.isNaN(Number(value))) return "Loan Amount must be a positive number.";
        return undefined;
      default:
        return undefined;
    }
  };

  const validateAll = (data: FormData): FormErrors => {
    const errors: FormErrors = {};
    (Object.keys(data) as Array<keyof FormData>).forEach((key) => {
      const error = validateField(key, String(data[key]));
      if (error && key !== "employmentType") {
        (errors as any)[key] = error;
      }
    });
    return errors;
  };

  const handleInput = (field: keyof FormData, value: string) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
    const fieldError = validateField(field, value);
    setFormErrors((prev) => ({ ...prev, [field]: fieldError }));
  };

  const callApi = async (url: string, options: RequestInit = {}) => {
    try {
      setLoading(true);
      setError("");
      const res = await fetch(url, {
        headers: { "Content-Type": "application/json" },
        ...options,
      });
      const json = await res.json();

      if (!res.ok) {
        const errMsg = (json?.detail || json?.message || "Unknown API error") as string;
        throw new Error(errMsg);
      }

      return json;
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Something went wrong";
      setError(msg);
      toast.error(msg);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const submitApplication = async () => {
    const errors = validateAll(formData);
    setFormErrors(errors);

    if (Object.keys(errors).length > 0) {
      const firstError = Object.values(errors)[0];
      toast.error(typeof firstError === "string" ? firstError : "Please fix form errors.");
      return;
    }

    try {
      const dobValue = formData.dob ? `${formData.dob}T00:00:00` : "";
      const body = {
        full_name: formData.fullName,
        pan: formData.pan,
        mobile: formData.mobile,
        dob: dobValue,
        employment_type: formData.employmentType,
        monthly_income: Number(formData.monthlyIncome),
        loan_amount: Number(formData.loanAmount),
      };

      const data = await callApi(`${API_BASE}/apply`, {
        method: "POST",
        body: JSON.stringify(body),
      });

      const newAppId = String(data?.data?.id || data?.id || data?.application_id || "");
      setApplicationId(newAppId);
      setApplicationStatus("DRAFT");
      setCurrentStep(1);
      setStatusMessage("Application submitted successfully (DRAFT)");
      setStepMessages([`Applied: ${newAppId}`]);
      setStepsDone({ kyc: false, credit: false, eligibility: false });
      setEligibility("");
      toast.success("Application created successfully!");
    } catch (e) {
      toast.error("Failed to create application.");
    }
  };

  const runKyc = async () => {
    if (!applicationId) {
      toast.error("No application ID available.");
      return;
    }
    try {
      const data = await callApi(`${API_BASE}/kyc/${applicationId}`, { method: "POST" });
      setStepsDone((prev) => ({ ...prev, kyc: true }));
      const result = data?.data || {};
      const status = (result?.status as string) || "KYC_COMPLETED";
      setApplicationStatus(status);
      setCurrentStep(status === "NOT_ELIGIBLE" ? 4 : 2);
      setStatusMessage(`KYC completed (${status})`);
      setStepMessages((prev) => [...prev, `KYC: ${result?.message || "Done"}`]);
      if (status === "NOT_ELIGIBLE") {
        toast.error("KYC failed; cannot proceed to credit check.");
      } else {
        toast.success("KYC check completed successfully");
      }
    } catch (e) {
      toast.error("KYC check failed.");
    }
  };

  const runCredit = async () => {
    if (!applicationId) {
      toast.error("No application ID available.");
      return;
    }
    if (applicationStatus !== "KYC_COMPLETED") {
      toast.error("Credit check only allowed after KYC completed.");
      return;
    }
    try {
      const data = await callApi(`${API_BASE}/credit/${applicationId}`, { method: "POST" });
      setStepsDone((prev) => ({ ...prev, credit: true }));
      const result = data?.data || {};
      const status = (result?.status as string) || "CREDIT_CHECK_COMPLETED";
      setApplicationStatus(status);
      setCurrentStep(status === "NOT_ELIGIBLE" ? 4 : 3);
      setStatusMessage(`Credit completed (${status})`);
      setStepMessages((prev) => [...prev, `Credit: ${result?.message || "Done"}`]);
      if (status === "NOT_ELIGIBLE") {
        toast.error("Credit check failed; cannot proceed to eligibility.");
      } else {
        toast.success("Credit verification completed successfully");
      }
    } catch (e) {
      toast.error("Credit check failed.");
    }
  };

  const checkEligibility = async () => {
    if (!applicationId) {
      toast.error("No application ID available.");
      return;
    }
    if (applicationStatus !== "CREDIT_CHECK_COMPLETED") {
      toast.error("Eligibility check only allowed after credit check completed.");
      return;
    }
    try {
      const data = await callApi(`${API_BASE}/eligibility/${applicationId}`, { method: "POST" });
      setStepsDone((prev) => ({ ...prev, eligibility: true }));
      const result = data?.data || {};
      const status = (result?.status as string) || "ELIGIBLE";
      setApplicationStatus(status);
      setCurrentStep(4);
      setStatusMessage(`Eligibility check completed (${status})`);
      setEligibility(result?.eligible ? "Eligible" : "Not eligible");
      setStepMessages((prev) => [...prev, `Eligibility: ${result?.message || "Done"}`]);
      if (status === "ELIGIBLE") {
        toast.success("Application is eligible.");
      } else {
        toast.error("Application is not eligible.");
      }
    } catch (e) {
      toast.error("Eligibility check failed.");
    }
  };

  const fetchAdminApplications = async () => {
    try {
      setAdminLoading(true);
      setError("");
      const data = await callApi(`${API_BASE}/admin`);
      // backend returns GenericResponse { status, message, data: { items: [...] } }
      const apps =
        Array.isArray(data)
          ? data
          : Array.isArray(data?.data)
          ? data.data
          : Array.isArray(data?.data?.items)
          ? data.data.items
          : [];
      setAdminApps(
        apps.map((item: any) => ({
          id: String(item.id),
          full_name: item.full_name || item.fullName || "-",
          status: item.status || "-",
          loan_amount: Number(item.loan_amount || item.loanAmount || 0),
        }))
      );
    } catch (e) {
      // error set in callApi
    } finally {
      setAdminLoading(false);
    }
  };

  return (
    <main className="min-h-screen px-4 py-10 sm:px-6 lg:px-10">
      <Toaster position="top-right" />
      <div className="mx-auto w-full max-w-5xl space-y-6">
        <div className="flex items-center justify-end">
          <button
            onClick={() => setIsDarkMode((prev) => !prev)}
            className="btn-toggle"
          >
            {isDarkMode ? "Switch to Light" : "Switch to Dark"}
          </button>
        </div>

        <section className="rounded-2xl card p-6 shadow-xl border border-white/60">
          <h1 className="text-3xl font-bold tracking-tight text-slate-900">Loan Origination System</h1>
          <p className="mt-2 text-sm text-slate-600 max-w-2xl">Modern workflow UI built for clarity and smooth decision flow. Apply, verify KYC, check credit, and compute eligibility—one screen, complete loan lifecycle.</p>
        </section>

        <section className="rounded-2xl card p-6 shadow-xl border border-white/60">
          <div className="mb-4">
            <h2 className="text-lg font-medium">Step Indicator</h2>
            <div className="mt-3 flex flex-wrap gap-2">
              {stepIndicator.map((step) => {
                const active = currentStep === step.id;
                const done = currentStep > step.id;
                return (
                  <span
                    key={step.id}
                    className={`rounded-full px-4 py-1 text-xs font-semibold ${
                      active ? "bg-blue-600 text-white" : done ? "bg-green-100 text-green-700" : "bg-slate-100 text-slate-600"
                    }`}
                  >
                    Step {step.id}: {step.title}
                  </span>
                );
              })}
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <div className="space-y-3">
              <h3 className="text-base font-semibold">A) Apply for Loan</h3>
              <div className="space-y-3">
                <input
                  type="text"
                  value={formData.fullName}
                  onChange={(e) => handleInput("fullName", e.target.value)}
                  placeholder="Full Name"
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none"
                />
                {formErrors.fullName && <p className="text-xs text-red-600">{formErrors.fullName}</p>}
                <input
                  type="text"
                  value={formData.pan}
                  onChange={(e) => handleInput("pan", e.target.value)}
                  placeholder="PAN"
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none"
                />
                {formErrors.pan && <p className="text-xs text-red-600">{formErrors.pan}</p>}
                <input
                  type="tel"
                  value={formData.mobile}
                  onChange={(e) => handleInput("mobile", e.target.value)}
                  placeholder="Mobile"
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none"
                />
                {formErrors.mobile && <p className="text-xs text-red-600">{formErrors.mobile}</p>}
                <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                  <input
                    type="date"
                    value={formData.dob}
                    onChange={(e) => handleInput("dob", e.target.value)}
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none"
                  />
                  {formErrors.dob && <p className="text-xs text-red-600">{formErrors.dob}</p>}
                  <select
                    value={formData.employmentType}
                    onChange={(e) => handleInput("employmentType", e.target.value)}
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none"
                  >
                    <option value="SALARIED">SALARIED</option>
                    <option value="SELF_EMPLOYED">SELF_EMPLOYED</option>
                  </select>
                </div>
                <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                  <input
                    type="number"
                    value={formData.monthlyIncome}
                    onChange={(e) => handleInput("monthlyIncome", e.target.value)}
                    placeholder="Monthly Income"
                    min="0"
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none"
                  />
                  {formErrors.monthlyIncome && <p className="text-xs text-red-600">{formErrors.monthlyIncome}</p>}
                  <input
                    type="number"
                    value={formData.loanAmount}
                    onChange={(e) => handleInput("loanAmount", e.target.value)}
                    placeholder="Loan Amount"
                    min="0"
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none"
                  />
                  {formErrors.loanAmount && <p className="text-xs text-red-600">{formErrors.loanAmount}</p>}
                </div>
                <button
                  disabled={loading || !isFormFilled || hasFormErrors}
                  onClick={submitApplication}
                  className={`w-full rounded-xl px-4 py-3 text-base font-semibold transition ${
                    loading || !isFormFilled || hasFormErrors
                      ? "btn-disabled"
                      : "btn-primary"
                  }`}
                >
                  {loading ? "Submitting..." : "Submit Application"}
                </button>
                {!isFormFilled && (
                  <p className="text-xs text-orange-600">Complete all fields to enable Submit.</p>
                )}
                {hasFormErrors && (
                  <p className="text-xs text-red-600">Fix red errors before submitting.</p>
                )}
              </div>
            </div>

            <div className="space-y-3">
              <h3 className="text-base font-semibold">B) Workflow Actions</h3>
              {!applicationId ? (
                <p className="rounded-lg border border-slate-300 bg-slate-50 p-3">Create an application first to enable workflow actions.</p>
              ) : (
                <div className="space-y-3">
                  <p className="text-sm font-medium">
                    Application ID: <span className="text-green-600 font-semibold">{applicationId}</span>
                  </p>
                  <p className="text-sm">
                    Status: <span className="font-semibold">{applicationStatus}</span>
                  </p>
                  <div className="grid grid-cols-1 gap-2">
                    <button
                      disabled={loading || applicationStatus !== "DRAFT"}
                      onClick={runKyc}
                      className={`rounded-lg px-4 py-2 text-white ${loading || applicationStatus !== "DRAFT" ? "bg-gray-400" : "bg-blue-600 hover:bg-blue-700"}`}
                    >
                      {loading ? "Running KYC..." : applicationStatus === "DRAFT" ? "Run KYC" : "KYC Done"}
                    </button>
                    <button
                      disabled={loading || applicationStatus !== "KYC_COMPLETED"}
                      onClick={runCredit}
                      className={`rounded-lg px-4 py-2 text-white ${loading || applicationStatus !== "KYC_COMPLETED" ? "bg-gray-400" : "bg-blue-600 hover:bg-blue-700"}`}
                    >
                      {loading ? "Running Credit..." : applicationStatus === "KYC_COMPLETED" ? "Run Credit Check" : "Credit Locked"}
                    </button>
                    <button
                      disabled={loading || applicationStatus !== "CREDIT_CHECK_COMPLETED"}
                      onClick={checkEligibility}
                      className={`rounded-lg px-4 py-2 text-white ${loading || applicationStatus !== "CREDIT_CHECK_COMPLETED" ? "bg-gray-400" : "bg-blue-600 hover:bg-blue-700"}`}
                    >
                      {loading ? "Checking Eligibility..." : applicationStatus === "CREDIT_CHECK_COMPLETED" ? "Check Eligibility" : "Eligibility Locked"}
                    </button>
                  </div>
                </div>
              )}

              <h3 className="text-base font-semibold">C) Status Display</h3>
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
                <p className="text-sm">Current status: <span className="text-green-600 font-semibold">{statusMessage}</span></p>
                {eligibility && (
                  <p className="mt-2 text-sm text-green-700">Eligibility result: <span className="text-green-600 font-semibold">{eligibility}</span></p>
                )}
                <div className="mt-2 space-y-1">
                  {stepMessages.map((msg, idx) => (
                    <p key={`${msg}-${idx}`} className="text-sm text-slate-700">• {msg}</p>
                  ))}
                </div>
              </div>

              {error && (
                <div className="rounded-lg border border-red-300 bg-red-50 p-3 text-sm text-red-700">API Error: {error}</div>
              )}
            </div>
          </div>
        </section>

        <section className="rounded-xl bg-white shadow-md p-6">
          <h2 className="text-lg font-semibold">Admin Actions</h2>
          <button
            onClick={fetchAdminApplications}
            disabled={adminLoading}
            className={`mt-4 rounded-lg px-4 py-2 font-medium text-white ${adminLoading ? "bg-gray-400" : "bg-blue-600 hover:bg-blue-700"}`}
          >
            {adminLoading ? "Loading applications..." : "Fetch All Applications"}
          </button>

          {adminApps.length > 0 && (
            <div className="mt-4 overflow-x-auto">
              <table className="min-w-full divide-y divide-slate-200">
                <thead>
                  <tr>
                    <th className="px-3 py-2 text-left text-xs font-semibold uppercase tracking-wide text-slate-500">ID</th>
                    <th className="px-3 py-2 text-left text-xs font-semibold uppercase tracking-wide text-slate-500">Name</th>
                    <th className="px-3 py-2 text-left text-xs font-semibold uppercase tracking-wide text-slate-500">Status</th>
                    <th className="px-3 py-2 text-left text-xs font-semibold uppercase tracking-wide text-slate-500">Loan Amount</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {adminApps.map((app) => (
                    <tr key={app.id} className="hover:bg-slate-50">
                      <td className="px-3 py-2 text-sm text-slate-700">{app.id}</td>
                      <td className="px-3 py-2 text-sm text-slate-700">{app.full_name}</td>
                      <td className="px-3 py-2 text-sm text-slate-700">{app.status}</td>
                      <td className="px-3 py-2 text-sm text-slate-700">{app.loan_amount}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </div>
    </main>
  );
}
