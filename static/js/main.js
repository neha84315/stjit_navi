/**
 * STJIT NAVI - Smart Campus Navigation System
 * Main JavaScript Controller
 */

document.addEventListener("DOMContentLoaded", function () {
    console.log("STJIT Navi initialized successfully.");

    // 1. Initialize AI Navigation Assistant Widget
    initAIAssistant();

    // 2. Initialize Outside Directions Handler
    initDirectionsHandler();

    // 3. Navbar shadow on scroll
    initNavbarScroll();

    // 4. Initialize Top Header Search Bar
    initHeaderSearch();
});

/* ----------------------------------------------------
   1. AI Navigation Assistant Interactive Frontend Widget
   ---------------------------------------------------- */
function initAIAssistant() {
    const toggleBtn = document.getElementById("aiToggleBtn");
    const chatWindow = document.getElementById("aiChatWindow");
    const closeBtn = document.getElementById("aiCloseBtn");
    const sendBtn = document.getElementById("aiSendBtn");
    const chatInput = document.getElementById("aiChatInput");
    const chatBody = document.getElementById("aiChatBody");

    if (!toggleBtn || !chatWindow) return;

    // Toggle Chat Window
    toggleBtn.addEventListener("click", () => {
        const isHidden = chatWindow.style.display === "none" || chatWindow.style.display === "";
        chatWindow.style.display = isHidden ? "flex" : "none";
        if (isHidden && chatInput) chatInput.focus();
    });

    if (closeBtn) {
        closeBtn.addEventListener("click", () => {
            chatWindow.style.display = "none";
        });
    }

    // Send Message on button click or Enter key
    if (sendBtn && chatInput) {
        sendBtn.addEventListener("click", () => sendMessage());
        chatInput.addEventListener("keydown", (e) => {
            if (e.key === "Enter") {
                e.preventDefault();
                sendMessage();
            }
        });
    }

    // Function to append a chat bubble
    window.appendChatMessage = function (sender, text) {
        const bubble = document.createElement("div");
        bubble.className = `chat-bubble ${sender}`;
        bubble.innerHTML = text;
        chatBody.appendChild(bubble);
        chatBody.scrollTop = chatBody.scrollHeight;
    };

    // Quick chip click handler
    window.askChip = function (questionText) {
        if (chatInput) {
            chatInput.value = questionText;
            sendMessage();
        }
    };

    function sendMessage() {
        const query = chatInput.value.trim();
        if (!query) return;

        // User bubble
        appendChatMessage("user", escapeHtml(query));
        chatInput.value = "";

        // Simulated AI Assistant Response
        setTimeout(() => {
            const botReply = generateSmartResponse(query);
            appendChatMessage("bot", botReply);
        }, 500);
    }

    function generateSmartResponse(text) {
        const q = text.toLowerCase();

        if (q.includes("cse") || q.includes("computer science")) {
            return `<strong>CSE Department:</strong> Located on the 1st Floor of the Main Academic Block. It features modern labs including Systems Lab, Cloud Lab, and Programming Labs. HOD: Dr. S. C. Hiremath.`;
        }
        if (q.includes("ise") || q.includes("information science")) {
            return `<strong>ISE Department:</strong> Information Science &amp; Engineering offers 4-year B.E. studies focused on software engineering, databases, and cloud systems. HOD: Dr. P. N. Kulkarni.`;
        }
        if (q.includes("eee") || q.includes("electrical")) {
            return `<strong>EEE Department:</strong> Electrical &amp; Electronics Engineering covers power systems, electrical machines, and embedded electronics. HOD: Dr. R. B. Patil.`;
        }
        if (q.includes("reach") || q.includes("route") || q.includes("direction") || q.includes("bus stand") || q.includes("railway")) {
            return `<strong>Outside Navigation:</strong> STJIT is situated along the PB Road Bypass in Ranebennur. It is approximately 3.5 km from Ranebennur Railway Station and 2.8 km from KSRTC Bus Stand. Click <em>'Get Directions'</em> on the homepage for Google Maps GPS navigation!`;
        }
        if (q.includes("course") || q.includes("b.e") || q.includes("branch")) {
            return `<strong>Offered Programs:</strong> STJIT offers 4-year B.E. programs in CSE, ISE, ECE, EEE, Civil, and Mechanical Engineering under VTU Belagavi.`;
        }
        if (q.includes("admission") || q.includes("intake") || q.includes("eligibility")) {
            return `<strong>Admissions:</strong> Eligibility is 10+2/PUC with 45% aggregate in Physics & Mathematics + Chemistry/CS. Admissions are conducted through KCET and COMEDK.`;
        }
        if (q.includes("indoor") || q.includes("dijkstra") || q.includes("campus map")) {
            return `<strong>Campus Navigation Notice:</strong> The indoor campus floor map and Dijkstra's shortest-path navigation are currently staged and ready. Full indoor pathways will be populated with tomorrow's campus structure!`;
        }

        return `Hello! I am your STJIT Navi Assistant. You can ask me about directions to STJIT, the CSE Department, campus locations, courses, and faculty. How can I assist you today?`;
    }
}

/* ----------------------------------------------------
   2. Outside Google Maps Directions
   ---------------------------------------------------- */
function initDirectionsHandler() {
    const startInput = document.getElementById("startLocationInput");
    const calcBtn = document.getElementById("calcDirectionsBtn");
    const gpsBtn = document.getElementById("useGpsBtn");

    const stjitDestQuery = "S.T.J.+Institute+of+Technology,+PB+Road,+Bypass,+Ranebennur,+Karnataka+581115";

    if (calcBtn && startInput) {
        calcBtn.addEventListener("click", function () {
            const origin = startInput.value.trim();
            if (!origin) {
                alert("Please enter your starting location or city.");
                return;
            }
            const gmapsUrl = `https://www.google.com/maps/dir/?api=1&origin=${encodeURIComponent(origin)}&destination=${stjitDestQuery}&travelmode=driving`;
            window.open(gmapsUrl, "_blank");
        });
    }

    if (gpsBtn) {
        gpsBtn.addEventListener("click", function () {
            if ("geolocation" in navigator) {
                gpsBtn.innerHTML = `<span class="spinner-border spinner-border-sm" role="status"></span> Detecting GPS...`;
                navigator.geolocation.getCurrentPosition(
                    function (position) {
                        const lat = position.coords.latitude;
                        const lng = position.coords.longitude;
                        gpsBtn.innerHTML = `<i class="bi bi-geo-alt-fill"></i> Use My GPS Location`;
                        const gmapsUrl = `https://www.google.com/maps/dir/?api=1&origin=${lat},${lng}&destination=${stjitDestQuery}&travelmode=driving`;
                        window.open(gmapsUrl, "_blank");
                    },
                    function (error) {
                        gpsBtn.innerHTML = `<i class="bi bi-geo-alt-fill"></i> Use My GPS Location`;
                        alert("Could not retrieve GPS location. Please type your starting city manually.");
                    }
                );
            } else {
                alert("Geolocation is not supported by your browser. Please type your city.");
            }
        });
    }
}

/* ----------------------------------------------------
   3. Navbar Scroll Elevation
   ---------------------------------------------------- */
function initNavbarScroll() {
    const navbar = document.querySelector(".navbar-custom");
    if (!navbar) return;

    window.addEventListener("scroll", function () {
        if (window.scrollY > 40) {
            navbar.style.boxShadow = "0 4px 20px rgba(0, 0, 0, 0.1)";
        } else {
            navbar.style.boxShadow = "0 2px 15px rgba(0, 0, 0, 0.06)";
        }
    });
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.innerText = text;
    return div.innerHTML;
}
function initHeaderSearch() {
    const searchInput = document.getElementById("globalSearchInput");
    if (!searchInput) return;

    searchInput.addEventListener("keydown", function (e) {
        if (e.key === "Enter") {
            e.preventDefault();
            const q = searchInput.value.trim().toLowerCase();
            if (!q) return;

            if (q.includes("cse") || q.includes("computer")) {
                window.location.href = "/departments#dept-CSE";
            } else if (q.includes("admiss")) {
                window.location.href = "/admissions";
            } else if (q.includes("placement") || q.includes("job")) {
                window.location.href = "/placements";
            } else if (q.includes("workshop") || q.includes("event")) {
                window.location.href = "/workshops";
            } else if (q.includes("facult") || q.includes("prof")) {
                window.location.href = "/faculty";
            } else if (q.includes("course") || q.includes("b.e")) {
                window.location.href = "/courses";
            } else if (q.includes("direct") || q.includes("map") || q.includes("reach") || q.includes("location")) {
                window.location.href = "/directions";
            } else if (q.includes("navigat") || q.includes("campus") || q.includes("indoor")) {
                window.location.href = "/explore";
            } else if (q.includes("contact")) {
                window.location.href = "/contact";
            } else {
                // Open AI Assistant with the search query
                const aiToggle = document.getElementById("aiToggleBtn");
                if (aiToggle) {
                    aiToggle.click();
                    const aiInput = document.getElementById("aiChatInput");
                    if (aiInput) {
                        aiInput.value = searchInput.value;
                        document.getElementById("aiSendBtn").click();
                    }
                }
            }
        }
    });
}
