/* Arena canvas — a live, low-resolution simulation of the CodeGuru Xtreme arena.
   The real arena is 64KB of memory drawn as 256x256 pixels, which is exactly what
   this canvas is: warriors write bytes into it, and a warrior dies when it runs
   into a byte that is not its own. Decorative only, but faithful to the game. */
(function () {
    "use strict";

    var SIZE = 256;

    function createArena(canvas, options) {
        var ctx = canvas.getContext("2d");
        if (!ctx) return null;

        var opts = options || {};
        var palette = opts.palette || ["#e0202b", "#f4efe4", "#34d3c0"];
        var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

        var image = ctx.createImageData(SIZE, SIZE);
        var data = image.data;
        var owner = new Int8Array(SIZE * SIZE); // -1 = free, otherwise warrior index
        var frame = 0;
        var running = true;

        function clearArena() {
            for (var i = 0; i < data.length; i += 4) {
                var pixel = i / 4;
                var x = pixel % SIZE;
                var y = Math.floor(pixel / SIZE);
                var onGrid = x % 32 === 0 || y % 32 === 0;
                data[i] = onGrid ? 16 : 7;
                data[i + 1] = onGrid ? 22 : 10;
                data[i + 2] = onGrid ? 36 : 18;
                data[i + 3] = 255;
            }
            owner.fill(-1);
        }

        function colorOf(index) {
            var hex = palette[index % palette.length];
            return [
                parseInt(hex.slice(1, 3), 16),
                parseInt(hex.slice(3, 5), 16),
                parseInt(hex.slice(5, 7), 16),
            ];
        }

        var colors = palette.map(function (_h, index) {
            return colorOf(index);
        });

        function spawn(index) {
            var kind = Math.random();
            var dx = kind < 0.5 ? 1 + Math.floor(Math.random() * 3) : 2 + Math.floor(Math.random() * 6);
            var dy = Math.random() < 0.5 ? 0 : (Math.random() < 0.5 ? 1 : 2);
            return {
                color: index,
                x: Math.floor(Math.random() * SIZE),
                y: Math.floor(Math.random() * SIZE),
                dx: dx,
                dy: dy,
                // bombers spray wide, scanners walk in small steps, replicators copy blocks
                body: 2 + Math.floor(Math.random() * 5),
                written: 0,
                max: 150 + Math.floor(Math.random() * 450),
            };
        }

        var WARRIOR_COUNT = 6;
        var warriors = [];
        for (var w = 0; w < WARRIOR_COUNT; w += 1) warriors.push(spawn(w % palette.length));

        function write(pos, warriorIndex) {
            if (pos < 0 || pos >= SIZE * SIZE) return;
            var warrior = warriors[warriorIndex];
            var colorIndex = warrior.color;
            var current = owner[pos];
            if (current !== -1 && current !== colorIndex) {
                // Hitting another warrior's code kills the writer: restart it.
                warriors[warriorIndex] = spawn(colorIndex);
                return;
            }
            owner[pos] = colorIndex;
            var rgb = colors[colorIndex];
            var offset = pos * 4;
            data[offset] = rgb[0];
            data[offset + 1] = rgb[1];
            data[offset + 2] = rgb[2];
            data[offset + 3] = 255;
            warrior.written += 1;
        }

        function writeBlock(index) {
            var warrior = warriors[index];
            for (var b = 0; b < warrior.body; b += 1) {
                var x = (warrior.x + b) % SIZE;
                var y = warrior.y;
                write(y * SIZE + x, index);
            }
        }

        function step() {
            for (var w = 0; w < warriors.length; w += 1) {
                var warrior = warriors[w];
                writeBlock(w);
                warrior.x = (warrior.x + warrior.dx) % SIZE;
                warrior.y = (warrior.y + warrior.dy) % SIZE;
                if (Math.random() < 0.01) {
                    // an occasional turn keeps the traces from lining up
                    warrior.dy = warrior.dy === 0 ? 1 : warrior.dy;
                }
                if (warrior.written > warrior.max) {
                    warriors[w] = spawn(w % palette.length);
                }
            }
            ctx.putImageData(image, 0, 0);
            frame += 1;
            if (frame % 1500 === 0) {
                // Start a fresh round now and then.
                clearArena();
            }
        }

        clearArena();
        // Pre-fill so the first frame already looks like a live arena.
        for (var i = 0; i < 500; i += 1) step();

        if (reduced) {
            ctx.putImageData(image, 0, 0);
            return { pause: function () {}, resume: function () {} };
        }

        var timer = null;
        function loop() {
            if (!running) return;
            step();
            timer = window.setTimeout(loop, 40);
        }
        loop();

        return {
            pause: function () {
                running = false;
                window.clearTimeout(timer);
            },
            resume: function () {
                if (running) return;
                running = true;
                loop();
            },
        };
    }

    function init() {
        var canvases = document.querySelectorAll("[data-arena]");
        if (!canvases.length) return;

        canvases.forEach(function (canvas) {
            canvas.width = SIZE;
            canvas.height = SIZE;
            var arena = createArena(canvas);
            if (!arena || !("IntersectionObserver" in window)) return;
            var io = new IntersectionObserver(function (entries) {
                entries.forEach(function (entry) {
                    if (entry.isIntersecting) arena.resume();
                    else arena.pause();
                });
            }, { threshold: 0.05 });
            io.observe(canvas);
        });
    }

    document.addEventListener("DOMContentLoaded", init);
})();
