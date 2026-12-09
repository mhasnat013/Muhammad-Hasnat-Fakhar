#!/usr/bin/env python3
"""Build PDC Lab 13 report (docx) from measured values only. No numbers invented."""
import shutil
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SRC = "/home/hatch/workspace/pdc-lab13"
LOGO = "/tmp/tmpl/word/media/image1.png"
OUT = "/home/hatch/workspace/your_files/232436-M.HasnatFakhar-Lab13.docx"

NAVY = RGBColor(0x1F, 0x38, 0x64)
DARK = RGBColor(0x1F, 0x1F, 0x1F)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
NAVY_HEX = "1F3864"
LIGHT_GREY = "D9E2F3"
NOTE_FILL = "FFF2CC"

doc = Document()
# A4, comfortable margins
sec = doc.sections[0]
sec.page_width = Inches(8.27)
sec.page_height = Inches(11.69)
sec.top_margin = Inches(0.6)
sec.bottom_margin = Inches(0.6)
sec.left_margin = Inches(0.7)
sec.right_margin = Inches(0.7)

style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)
style.paragraph_format.space_after = Pt(6)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)


def set_cell_text(cell, text, bold=False, size=11, color=None, align=None):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(2)
    if align is not None:
        p.alignment = align
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    return p


def add_table(headers, rows, widths=None, font_size=10):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        shade(hdr[i], NAVY_HEX)
        set_cell_text(hdr[i], h, bold=True, size=font_size, color=WHITE)
    for r in rows:
        cells = t.add_row().cells
        for i, v in enumerate(r):
            set_cell_text(cells[i], str(v), size=font_size)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    doc.add_paragraph()
    return t


def heading(text, level=1):
    h = doc.add_heading(text, level=level)
    for r in h.runs:
        r.font.color.rgb = NAVY
    return h


def para(text, bold=False, italic=False, size=11):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    r.font.size = Pt(size)
    return p


def numbered(items, size=11):
    for i, it in enumerate(items, start=1):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.first_line_indent = Inches(-0.25)
        r = p.add_run(f"{i}. {it}")
        r.font.size = Pt(size)


def shot(path, width=6.3, max_height=9.2):
    # Shrink wide shots that are too tall to fit on one page with their
    # heading, so the heading is never stranded alone on a blank page.
    from PIL import Image
    iw, ih = Image.open(path).size
    if width * ih / iw > max_height:
        width = max_height * iw / ih
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    p.add_run().add_picture(path, width=Inches(width))
    return p


def subhead(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(12)
    r.font.color.rgb = NAVY
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    return p


# ---------- Logo + title ----------
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run().add_picture(LOGO, width=Inches(5.5))

t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Air University")
r.bold = True
r.font.size = Pt(16)
r.font.color.rgb = NAVY

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run("Lab 13: GPU Architecture & Introduction to CUDA (C# Edition — .NET 8 + ILGPU)")
r.bold = True
r.font.size = Pt(14)
r.font.color.rgb = NAVY
title.paragraph_format.space_after = Pt(10)

# ---------- Header table ----------
ht = doc.add_table(rows=0, cols=2)
ht.style = "Table Grid"
header_rows = [
    ("Name:", "Muhammad Hasnat Fakhar"),
    ("Class/Section:", "BSCSev-F23-C"),
    ("Reg ID:", "232436"),
    ("Subject:", "Parallel and Distributed Computing Lab (CS-426L)"),
    ("Task:", "Lab Task 13"),
    ("Date:", "09/12/2026"),
]
for label, val in header_rows:
    cells = ht.add_row().cells
    shade(cells[0], LIGHT_GREY)
    set_cell_text(cells[0], label, bold=True, size=11)
    set_cell_text(cells[1], val, size=11)
for row in ht.rows:
    row.cells[0].width = Inches(1.6)
    row.cells[1].width = Inches(5.3)

# Cover ends here — Task 1 starts on the next page
doc.add_page_break()

# =====================================================================
# TASK 1
# =====================================================================
heading("Task 1: Thread Indexing")
subhead("Code:")
shot(f"{SRC}/Task1-ThreadIndex/code.png")
subhead("Output:")
shot(f"{SRC}/Task1-ThreadIndex/output.png")
subhead("Result Table")
add_table(
    ["Blocks × threads", "Total", "Warps/block", "Indices 0..N-1 exactly once?", "Lines in block order?"],
    [
        ["3×4", "12", "1", "Y", "Y"],
        ["2×8", "16", "2", "Y", "Y"],
        ["1×40", "40", "10 (computed, NOT RUN)",
         "NOT RUN — ArgumentOutOfRangeException: Invalid group dimensions (40,1,1) (exceeds maximum (16,16,16))",
         "NOT RUN"],
        ["4×32", "128", "8 (computed, NOT RUN)",
         "NOT RUN — same error for (32,1,1)", "NOT RUN"],
    ],
    widths=[1.1, 0.6, 1.3, 2.2, 1.2], font_size=10,
)
para("Observations: Formula check — in the 3×4 run, block 2, thread 3 gives global index "
     "2×4+3 = 11, which matches the printed output. The two larger launches (40 and 32 threads "
     "per block) could not run on this accelerator because its maximum group size is 16 threads; "
     "their warp counts above are computed values only.", italic=True)
subhead("Discussion Answers")
numbered([
    "A warp is the group of threads that a multiprocessor executes together in lockstep. "
    "The warp size here is 4 (on a real NVIDIA GPU a warp is 32 threads). Thread 35 in the "
    "1×40 launch could not run here because 40 threads exceeds the 16-thread cap. Computed: "
    "on this accelerator (warp size 4) thread 35 would be in warp 35/4 = 8, lane 35%4 = 3; "
    "on a real GPU (warp size 32) it would be in warp 1, lane 3.",
    "The order in which the threads of a block actually run is decided by the hardware "
    "scheduler and is not guaranteed, so a program that relies on a particular order has a "
    "race. Our output only looks ordered because the host prints the result buffers "
    "afterwards, not because the threads ran in that order.",
    "1-D: global index = blockIdx.x × blockDim.x + threadIdx.x. Check: block 2, thread 3 "
    "in the 3×4 run gives 2×4+3 = 11, exactly as printed. 2-D: global index = "
    "(blockIdx.y × gridDim.x + blockIdx.x) × (blockDim.x × blockDim.y) + "
    "threadIdx.y × blockDim.x + threadIdx.x.",
    "We launch more threads than elements so that every element is covered even when N is "
    "not a multiple of the block size. Each thread must first check i < N, otherwise the "
    "extra threads read and write past the end of the arrays.",
    "The limit is the maximum number of threads per block. Here MaxNumThreadsPerGroup = 16, "
    "read from the accelerator properties in Task 2 and confirmed by the launch error in "
    "Task 1. The maximum group size is (16, 16, 16).",
])
doc.add_page_break()

# =====================================================================
# TASK 2
# =====================================================================
heading("Task 2: Device Information (Device Query)")
subhead("Code:")
shot(f"{SRC}/Task2-DeviceInfo/code.png")
subhead("Output:")
shot(f"{SRC}/Task2-DeviceInfo/output.png")
subhead("Result Table — (a) GPU properties as reported")
add_table(
    ["Property", "Value as reported"],
    [
        ["Device", "CPUAccelerator (CPU)"],
        ["Streaming multiprocessors", "1"],
        ["Warp size", "4"],
        ["Max threads per block", "16"],
        ["Registers per block", "Not exposed by ILGPU (not available on this machine)"],
        ["Shared memory per block", "ILGPU reports MaxSharedMemoryPerGroup = 2147483647 bytes, which is a host sentinel value (int MaxValue), NOT physical memory"],
        ["L2 cache", "Not exposed by ILGPU (not available)"],
        ["Constant memory", "MaxConstantMemory = 2147483647 bytes, same sentinel note"],
        ["Global memory", "MemorySize = 9223372036854775807 bytes, same sentinel note (long MaxValue, not physical)"],
        ["Max group size", "(16, 16, 16)"],
        ["Max grid size", "(2147483647, 65535, 65535)"],
        ["Max threads per multiprocessor", "16"],
        ["Max threads total", "16"],
    ],
    widths=[2.0, 4.9], font_size=10,
)
subhead("Result Table — (b) GPU vs CPU")
add_table(
    ["Memory", "GPU", "CPU counterpart", "Shared by"],
    [
        ["Registers", "Per-thread registers, count not exposed", "CPU registers", "One thread"],
        ["Shared memory / L1", "Shared memory per block (sentinel, see above)", "L1d cache 96 KiB (2 instances)", "One block / one core"],
        ["L2 cache", "Not exposed", "L2 cache 2 MiB (2 instances)", "Core(s)"],
        ["Constant memory", "Constant memory (sentinel)", "No direct equivalent (read-only data lives in L1/L2 cache)", "All threads (GPU) / all cores (CPU)"],
        ["Global memory", "Global memory (host RAM via CPU accelerator; sentinel value)", "RAM 7.8 GiB", "Whole device / whole system"],
    ],
    widths=[1.2, 2.1, 2.2, 1.4], font_size=10,
)
para("Datasheet GPU bandwidth: NOT AVAILABLE — there is no GPU on this machine, so no datasheet "
     "value exists to fill in.", italic=True)
subhead("Discussion Answers")
numbered([
    "The fastest memory is registers (per-thread, on-chip) and the largest is global memory — "
    "here that is host RAM reached through the CPU accelerator, since there is no dedicated "
    "GPU memory on this machine. On the CPU the same pattern holds: registers are the "
    "fastest and smallest, and RAM (7.8 GiB) is the largest and slowest.",
    "Shared memory is small because it is scarce on-chip SRAM on each multiprocessor, shared "
    "by every block resident on that multiprocessor. The programmer must explicitly copy "
    "data into it and manage it, while a CPU cache is filled and evicted automatically by "
    "the hardware.",
    "The register file on each multiprocessor is fixed in size, so a kernel that uses many "
    "registers per thread fits fewer threads (and fewer blocks) on the multiprocessor at "
    "once — occupancy falls.",
    "A GPU hides latency with massive multithreading: when one warp stalls waiting for "
    "memory, the scheduler instantly switches to another ready warp, so the multiprocessor "
    "stays busy.",
    "One multiprocessor here holds at most 16 threads (max threads per multiprocessor = 16, "
    "and there is only 1 multiprocessor), so the whole device holds at most 16 threads resident.",
])
doc.add_page_break()

# =====================================================================
# TASK 3
# =====================================================================
heading("Task 3: Vector Addition (First CUDA Kernel)")
para("Note: kernel times include the one-time ILGPU kernel compilation — Task 3 has no warm-up "
     "launch, so the first timed launch pays the compilation cost.", italic=True)
subhead("Code:")
shot(f"{SRC}/Task3-VecAdd/code.png")
subhead("Output:")
shot(f"{SRC}/Task3-VecAdd/output.png")
subhead("Result Table")
para("16 threads/block — the sheet's 256 threads exceeds the 16-thread cap. Second runs. "
     "All correct = YES, 0 mismatches.", italic=True)
add_table(
    ["N", "H2D ms", "Kernel ms", "D2H ms", "GPU total ms", "CPU ms", "Correct"],
    [
        ["1048576", "67.165", "13791.886", "18.935", "13877.986", "5.009", "YES"],
        ["4194304", "167.879", "52112.632", "178.139", "52458.650", "14.594", "YES"],
        ["16777216", "224.001", "147833.621", "227.319", "148284.942", "110.447", "YES"],
        ["33554432", "309.747", "295230.046", "290.848", "295830.640", "207.863", "YES"],
    ],
    widths=[1.15, 0.85, 1.1, 0.85, 1.15, 0.85, 0.75], font_size=10,
)
para("Observations: For N = 16777216 the effective kernel bandwidth prints 0.0 GB/s (true value "
     "~0.001 GB/s: 3×N×4 bytes / 147833.621 ms). H2D transfer rate = (2×N×4 bytes) / 224.001 ms = "
     "0.60 GB/s. Copy share of the GPU total: N = 1M: 86.1/13877.986 = 0.6%; N = 16M: "
     "451.3/148284.942 = 0.3%; N = 33M: 600.6/295830.640 = 0.2%.", italic=True)
subhead("Discussion Answers")
numbered([
    "Comparing the kernel only, the CPU reference is far faster: 5.009 ms vs 13791.886 ms at "
    "N = 1048576, and 110.447 ms vs 147833.621 ms at N = 16777216. Including the copies it "
    "is even worse (GPU total 13877.986 ms vs CPU 5.009 ms). Offloading did not pay off on "
    "this machine because the “GPU” is ILGPU's CPU accelerator, and Task 3's timed launch "
    "also includes the one-time kernel compilation.",
    "(N + T − 1)/T is ceiling division: it gives enough blocks to cover all N elements even "
    "when N is not a multiple of T. Without the i < N guard, the extra threads (up to T−1 "
    "of them) read and write past the end of the arrays — wrong results or a crash.",
    "A host pointer means nothing on the device; the kernel would access an invalid device "
    "address (wrong results or a crash). Only device buffers (dA, dB, dC) may be passed to "
    "the kernel.",
    "Vector addition is memory-bandwidth bound: it does one addition per 12 bytes moved (two "
    "4-byte reads plus one 4-byte write), so its speed is set by how fast data moves, not "
    "by arithmetic. The measured effective kernel bandwidth is ~0.001 GB/s (prints 0.0); no "
    "datasheet value is available to compare against because there is no GPU on this machine.",
    "The copy share of the GPU total falls as N grows: 0.6% at N = 1M, 0.3% at N = 16M, "
    "0.2% at N = 33M — here because kernel time dominates. In general, offloading pays off "
    "when the kernel work is large compared with the transfer cost, i.e. for large N and "
    "compute-heavy kernels.",
])
doc.add_page_break()

# =====================================================================
# TASK 4
# =====================================================================
heading("Task 4: Block-Size Sweep")
para("Note: a warm-up launch is used, so the timed launches exclude the one-time ILGPU kernel "
     "compilation.", italic=True)
subhead("Code:")
shot(f"{SRC}/Task4-BlockSweep/code.png")
subhead("Output:")
shot(f"{SRC}/Task4-BlockSweep/output.png")
subhead("Result Table")
para("N = 1048576, average of 2 launches, second run. The sheet's sizes 32/128/256/512/1024 at "
     "N = 16777216, Reps = 100 could NOT run — the 16-thread cap, and one launch costs ~1–9 s "
     "at this N.", italic=True)
add_table(
    ["Block size", "Grid", "Kernel ms/launch", "Bandwidth GB/s", "Correct"],
    [
        ["1", "1048576", "1036.1034", "0.0", "YES"],
        ["2", "524288", "3231.7002", "0.0", "YES"],
        ["4", "262144", "7818.1628", "0.0", "YES"],
        ["8", "131072", "8350.0195", "0.0", "YES"],
        ["16", "65536", "9239.1146", "0.0", "YES"],
    ],
    widths=[1.1, 1.1, 1.7, 1.4, 0.9], font_size=10,
)
subhead("Chart")
shot(f"{SRC}/Task4-BlockSweep/sweep_blocks.png")
para("Observations: Best block size is 1 thread/block (1036.1034 ms); slowest is 16 "
     "(9239.1146 ms), a factor of 9239.1146/1036.1034 = 8.92×. Bandwidth is 0.0 everywhere "
     "because 3×N×4 bytes / 1000–9000 ms = 0.001–0.012 GB/s, which rounds to 0.0 at one decimal. "
     "Repeatability (third run, same binary): 1048.7169 / 2657.3827 / 7790.4760 / 8955.1714 / "
     "8682.1828 ms — the same inverted trend. Per-group cost: ~1.0 µs/group at 1 thread/block, "
     "~141 µs/group at 16 threads/block.", italic=True)
subhead("Discussion Answers")
numbered([
    "The fastest was 1 thread/block (1036.1034 ms) and the slowest was 16 (9239.1146 ms), a "
    "factor of 8.92×. The sheet's sizes 32–1024 could not be run on this accelerator "
    "because of the 16-thread cap.",
    "On a real GPU a 32-thread block is a single warp that still occupies a whole block slot, "
    "so the multiprocessor can keep fewer warps resident than with 256-thread blocks. On "
    "THIS accelerator the inversion has a different cause: the per-group launch cost grows "
    "with threads per group (~1.0 µs/group at 1 thread vs ~141 µs/group at 16), so larger "
    "groups run slower — a CPU-accelerator artefact, not GPU behaviour.",
    "The differences between block sizes (up to 8.92×) are far larger than the run-to-run "
    "variation: the repeat run gave 1048.7 / 2657.4 / 7790.5 / 8955.2 / 8682.2 ms, i.e. "
    "the same trend with mostly under 8% variation (one size 17.8%).",
    "On a real GPU the kernel time becomes insensitive to block size once it is large enough, "
    "because vector addition is memory-bandwidth bound — time is set by bytes moved once "
    "enough warps are resident to saturate the bandwidth. Here the observed limit is the "
    "CPU accelerator's per-group execution cost, not memory bandwidth.",
])
doc.add_page_break()

# =====================================================================
# TASK 5
# =====================================================================
heading("Task 5: Image Kernels (Grayscale + Box Blur)")
subhead("Code:")
shot(f"{SRC}/Task5-ImageKernels/code.png")
subhead("Output:")
shot(f"{SRC}/Task5-ImageKernels/output.png")
subhead("Result Table")
para("Second runs. All correct = YES, 0 mismatches, byte-exact.", italic=True)
add_table(
    ["Image size", "Grayscale ms", "Box blur ms", "Correct"],
    [
        ["1024×1024", "1353.877", "1296.333", "YES"],
        ["2048×2048", "5501.709", "5191.643", "YES"],
        ["4096×4096", "14071.933", "12788.010", "YES"],
    ],
    widths=[1.6, 1.7, 1.7, 0.9], font_size=10,
)
para("Deviation note: the sheet's Math.Clamp in the Blur kernel does not compile under ILGPU "
     "1.5.3 (InternalCompilerException: Not supported IL instruction 'Throw'); the kernel uses "
     "manual clamping with identical semantics, while the CPU reference still uses Math.Clamp.",
     italic=True)
subhead("Discussion Answers")
numbered([
    "A 2-D grid is natural because an image is 2-D: thread (x, y) maps directly to pixel "
    "(x, y). Pixel index = y × W + x and the RGB index = 3 × (y × W + x).",
    "The GPU and CPU grayscale results must give exactly the same bytes because both use "
    "identical integer arithmetic, (77×r + 150×g + 29×b) >> 8, with no rounding. If floating "
    "point were used, rounding could differ between devices, so verification would need a "
    "tolerance (e.g. |difference| ≤ 1) instead of exact equality.",
    "The blur reads more per output pixel: grayscale reads 3 bytes per output pixel, while "
    "the blur reads 9 grey bytes (the 3×3 neighbourhood). Shared memory helps by loading "
    "each image tile plus a 1-pixel halo into shared memory once, so each thread reads its "
    "neighbours from fast shared memory instead of reading the same global-memory pixels up "
    "to 9 times.",
])

doc.save(OUT)
print("saved", OUT)
