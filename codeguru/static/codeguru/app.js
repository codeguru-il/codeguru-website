/* CodeGuru Xtreme — progressive enhancement only. No frameworks, no build step. */
(function () {
    "use strict";

    var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    /* Mobile navigation ---------------------------------------------------- */
    function initNav() {
        var toggle = document.querySelector("[data-nav-toggle]");
        var nav = document.querySelector("[data-nav]");
        if (!toggle || !nav) return;

        toggle.addEventListener("click", function () {
            var open = nav.classList.toggle("is-open");
            toggle.setAttribute("aria-expanded", open ? "true" : "false");
        });

        nav.addEventListener("click", function (event) {
            if (event.target.closest("a")) {
                nav.classList.remove("is-open");
                toggle.setAttribute("aria-expanded", "false");
            }
        });

        document.addEventListener("keydown", function (event) {
            if (event.key === "Escape") {
                nav.classList.remove("is-open");
                toggle.setAttribute("aria-expanded", "false");
            }
        });
    }

    /* Scroll reveal -------------------------------------------------------- */
    function initReveal() {
        var nodes = document.querySelectorAll("[data-reveal]");
        if (!nodes.length) return;

        if (reduceMotion || !("IntersectionObserver" in window)) {
            nodes.forEach(function (node) {
                node.classList.add("is-visible");
            });
            return;
        }

        var observer = new IntersectionObserver(
            function (entries) {
                entries.forEach(function (entry) {
                    if (!entry.isIntersecting) return;
                    var el = entry.target;
                    var delay = Number(el.getAttribute("data-reveal")) || 0;
                    window.setTimeout(function () {
                        el.classList.add("is-visible");
                    }, delay);
                    observer.unobserve(el);
                });
            },
            { rootMargin: "0px 0px -8% 0px", threshold: 0.12 }
        );

        nodes.forEach(function (node) {
            observer.observe(node);
        });
    }

    /* Pointer-tracked depth on cards --------------------------------------- */
    function initTilt() {
        if (reduceMotion || window.matchMedia("(pointer: coarse)").matches) return;

        document.querySelectorAll("[data-tilt]").forEach(function (card) {
            var frame = null;
            card.addEventListener("pointermove", function (event) {
                if (frame) return;
                frame = window.requestAnimationFrame(function () {
                    var rect = card.getBoundingClientRect();
                    var px = (event.clientX - rect.left) / rect.width;
                    var py = (event.clientY - rect.top) / rect.height;
                    card.style.setProperty("--ry", ((px - 0.5) * 7).toFixed(2) + "deg");
                    card.style.setProperty("--rx", ((0.5 - py) * 7).toFixed(2) + "deg");
                    card.style.setProperty("--mx", (px * 100).toFixed(1) + "%");
                    card.style.setProperty("--my", (py * 100).toFixed(1) + "%");
                    frame = null;
                });
            });
            card.addEventListener("pointerleave", function () {
                card.style.setProperty("--rx", "0deg");
                card.style.setProperty("--ry", "0deg");
            });
        });
    }

    /* Animated counters ---------------------------------------------------- */
    function initCounters() {
        var nodes = document.querySelectorAll("[data-count]");
        if (!nodes.length) return;

        nodes.forEach(function (node) {
            var target = Number(node.getAttribute("data-count")) || 0;
            if (reduceMotion) {
                node.textContent = String(target);
                return;
            }
            var start = null;
            var duration = 1100;
            function step(ts) {
                if (start === null) start = ts;
                var progress = Math.min((ts - start) / duration, 1);
                var eased = 1 - Math.pow(1 - progress, 3);
                node.textContent = String(Math.round(target * eased));
                if (progress < 1) window.requestAnimationFrame(step);
            }
            window.requestAnimationFrame(step);
        });
    }

    /* Live filter for the group directory ---------------------------------- */
    function initGroupFilter() {
        var input = document.querySelector("[data-group-filter]");
        if (!input) return;
        var cards = Array.prototype.slice.call(document.querySelectorAll("[data-group-card]"));
        var count = document.querySelector("[data-group-count]");
        var empty = document.querySelector("[data-group-empty]");

        function apply() {
            var term = input.value.trim().toLowerCase();
            var shown = 0;
            cards.forEach(function (card) {
                var haystack = card.getAttribute("data-search") || "";
                var match = !term || haystack.indexOf(term) !== -1;
                card.hidden = !match;
                if (match) shown += 1;
            });
            if (count) count.textContent = shown + " / " + cards.length;
            if (empty) empty.hidden = shown !== 0;
        }

        input.addEventListener("input", apply);
        apply();
    }

    /* Copy-to-clipboard buttons -------------------------------------------- */
    function toast(message) {
        var node = document.querySelector("[data-toast]");
        if (!node) {
            node = document.createElement("div");
            node.className = "toast";
            node.setAttribute("data-toast", "");
            node.setAttribute("role", "status");
            document.body.appendChild(node);
        }
        node.textContent = message;
        node.classList.add("is-visible");
        window.clearTimeout(node._timer);
        node._timer = window.setTimeout(function () {
            node.classList.remove("is-visible");
        }, 2200);
    }

    function initCopy() {
        document.querySelectorAll("[data-copy]").forEach(function (button) {
            button.addEventListener("click", function () {
                var value = button.getAttribute("data-copy");
                var done = function () {
                    toast(button.getAttribute("data-copy-label") || "Copied");
                };
                if (navigator.clipboard && navigator.clipboard.writeText) {
                    navigator.clipboard.writeText(value).then(done, function () {
                        toast("Copy failed — select the link manually");
                    });
                } else {
                    toast("Copy is not available in this browser");
                }
            });
        });
    }

    document.addEventListener("DOMContentLoaded", function () {
        initNav();
        initReveal();
        initTilt();
        initCounters();
        initGroupFilter();
        initCopy();
        // Fail-safe: never leave content hidden if the observer does not fire.
        window.setTimeout(function () {
            document.querySelectorAll("[data-reveal]:not(.is-visible)").forEach(function (node) {
                node.classList.add("is-visible");
            });
        }, 1200);
    });
})();

// decorative 3D wireframe globe
(function buildGlobe() {
    var host = document.querySelector(".hero-globe");
    if (!host) return;
    var stage = document.createElement("div");
    stage.className = "hero-globe__stage";
    for (var i = 0; i < 12; i += 1) {
        var ring = document.createElement("span");
        ring.className = "hero-globe__ring";
        ring.style.transform = "rotateY(" + (i * 15) + "deg)";
        stage.appendChild(ring);
    }
    for (var j = -3; j <= 3; j += 1) {
        var t = j / 4;
        var scale = Math.cos(Math.asin(t));
        var lat = document.createElement("span");
        lat.className = "hero-globe__ring hero-globe__ring--lat";
        lat.style.transform = "rotateX(90deg) translateZ(" + Math.round(t * 280) + "px) scale(" + scale.toFixed(3) + ")";
        stage.appendChild(lat);
    }
    host.appendChild(stage);
})();
