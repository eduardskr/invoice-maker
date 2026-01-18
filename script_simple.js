/**
 * Invoice Generator - no preview
 */

document.addEventListener("DOMContentLoaded", function () {
  console.log("✅ Invoice app started (no preview)");

  const downloadBtn = document.getElementById("downloadPdfBtn");
  if (downloadBtn) downloadBtn.addEventListener("click", downloadPdf);

  const clearBtn = document.getElementById("clearBtn");
  if (clearBtn) {
    clearBtn.addEventListener("click", () => {
      document.querySelectorAll("input, textarea").forEach((el) => (el.value = ""));
    });
  }
});

function getNumberValue(id) {
  const el = document.getElementById(id);
  return el ? parseFloat(el.value) || 0 : 0;
}

async function downloadPdf() {
  const payload = {
    freelancerName: document.getElementById("freelancerName")?.value || "",
    email: document.getElementById("email")?.value || "",
    phone: document.getElementById("phone")?.value || "",

    clientName: document.getElementById("clientName")?.value || "",
    clientEmail: document.getElementById("clientEmail")?.value || "",
    clientPhone: document.getElementById("clientPhone")?.value || "",

    projectName: document.getElementById("projectName")?.value || "",
    hours: getNumberValue("hours"),
    hourlyRate: getNumberValue("hourlyRate"),
    vat: getNumberValue("vat"),

    aiDescription: document.getElementById("aiDescription")?.value || "",
  };

  try {
    const res = await fetch("/api/generate-pdf", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      alert("Neizdevās ģenerēt PDF");
      return;
    }

    const blob = await res.blob();
    const url = URL.createObjectURL(blob);

    const a = document.createElement("a");
    a.href = url;
    a.download = "rekins.pdf";
    a.click();

    URL.revokeObjectURL(url);
  } catch (e) {
    console.error(e);
    alert("Radās kļūda ģenerējot PDF");
  }
}
