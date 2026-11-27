"""
Generate a professional PDF document for the capstone project.
Covers: algorithms, dashboard functions, scoring methodology, and final solution.
"""

from fpdf import FPDF
import os

OUTPUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Project_Technical_Document.pdf")


class ProjectPDF(FPDF):
    """Custom PDF with header/footer styling."""

    def header(self):
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(100, 100, 100)
        self.cell(0, 8, "Automated Data Profiling & Analytical-Impact Prioritization Dashboard  |  Batch 46", align="C")
        self.ln(4)
        self.set_draw_color(99, 102, 241)
        self.set_line_width(0.5)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(6)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    def section_title(self, title):
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(99, 102, 241)
        self.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(99, 102, 241)
        self.set_line_width(0.3)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)

    def sub_title(self, title):
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(59, 130, 246)
        self.cell(0, 9, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def sub_sub_title(self, title):
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(40, 40, 40)
        self.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def body_text(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(50, 50, 50)
        self.multi_cell(0, 5.5, text)
        self.ln(2)

    def bold_text(self, text):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 5.5, text)
        self.ln(1)

    def code_block(self, text):
        self.set_font("Courier", "", 9)
        self.set_fill_color(240, 240, 245)
        self.set_text_color(40, 40, 40)
        x = self.get_x()
        y = self.get_y()
        lines = text.strip().split("\n")
        block_height = len(lines) * 5 + 6
        if y + block_height > 270:
            self.add_page()
        self.rect(10, self.get_y(), 190, block_height, style="F")
        self.ln(3)
        for line in lines:
            self.cell(5)
            self.cell(0, 5, line, new_x="LMARGIN", new_y="NEXT")
        self.ln(4)

    def add_table(self, headers, data, col_widths=None):
        if col_widths is None:
            col_widths = [190 / len(headers)] * len(headers)
        # Check if table fits on page
        needed = (len(data) + 1) * 7 + 5
        if self.get_y() + needed > 270:
            self.add_page()
        # Header
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(99, 102, 241)
        self.set_text_color(255, 255, 255)
        for i, h in enumerate(headers):
            self.cell(col_widths[i], 7, h, border=1, fill=True, align="C")
        self.ln()
        # Rows
        self.set_font("Helvetica", "", 9)
        self.set_text_color(50, 50, 50)
        fill = False
        for row in data:
            if self.get_y() > 270:
                self.add_page()
            if fill:
                self.set_fill_color(245, 245, 250)
            else:
                self.set_fill_color(255, 255, 255)
            for i, val in enumerate(row):
                self.cell(col_widths[i], 7, str(val), border=1, fill=True)
            self.ln()
            fill = not fill
        self.ln(3)

    def bullet(self, text, indent=10):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(50, 50, 50)
        x = self.get_x()
        self.cell(indent)
        self.cell(4, 5.5, "-")
        self.multi_cell(190 - indent - 4, 5.5, text)

    def highlight_box(self, text, color=(99, 102, 241)):
        if self.get_y() > 255:
            self.add_page()
        self.set_fill_color(color[0], color[1], color[2])
        self.set_draw_color(color[0], color[1], color[2])
        y = self.get_y()
        self.rect(10, y, 3, 20, style="F")
        self.set_xy(16, y + 2)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(color[0], color[1], color[2])
        self.multi_cell(180, 5.5, text)
        self.ln(4)


def generate_pdf():
    pdf = ProjectPDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)

    # ═══════════════════════════════════════════
    # TITLE PAGE
    # ═══════════════════════════════════════════
    pdf.add_page()
    pdf.ln(40)
    pdf.set_font("Helvetica", "B", 28)
    pdf.set_text_color(99, 102, 241)
    pdf.cell(0, 15, "DataScope Pro", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.set_font("Helvetica", "", 14)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(0, 8, "Automated Data Profiling &", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "Analytical-Impact Prioritization Dashboard", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(15)
    pdf.set_draw_color(99, 102, 241)
    pdf.set_line_width(1)
    pdf.line(60, pdf.get_y(), 150, pdf.get_y())
    pdf.ln(15)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(60, 60, 60)
    pdf.cell(0, 8, "Complete Technical Document", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "Algorithms, Dashboard Functions & Final Solution", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(15)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 7, "Capstone Project - Batch 46", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7, "Data Science & Big Data Analytics", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(25)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 7, "Technology Stack: Python | Streamlit | Pandas | Plotly | rapidfuzz | SciPy", align="C", new_x="LMARGIN", new_y="NEXT")

    # ═══════════════════════════════════════════
    # TABLE OF CONTENTS
    # ═══════════════════════════════════════════
    pdf.add_page()
    pdf.section_title("Table of Contents")
    pdf.ln(3)
    toc = [
        ("1.", "Problem Statement", "3"),
        ("2.", "Final Solution & Main Output", "4"),
        ("3.", "System Architecture & Data Flow", "5"),
        ("4.", "Algorithms Used - Detailed Explanation", "6"),
        ("  4.1", "Semantic Type Inference", "6"),
        ("  4.2", "Column-Level Profiling", "6"),
        ("  4.3", "Missing Value Analysis", "7"),
        ("  4.4", "Exact Duplicate Detection", "8"),
        ("  4.5", "Near-Duplicate Detection (Key Algorithm)", "8"),
        ("  4.6", "Format Inconsistency Detection", "10"),
        ("  4.7", "Data Type Incompatibility Detection", "10"),
        ("  4.8", "Outlier Detection - IQR Method", "11"),
        ("  4.9", "Outlier Detection - Z-Score Method", "12"),
        ("  4.10", "Analytical Impact Scoring (Core Innovation)", "12"),
        ("5.", "Dashboard Tabs - Functions & Algorithms", "15"),
        ("6.", "Performance Tracking", "18"),
        ("7.", "Evaluation Datasets", "18"),
        ("8.", "Summary & Conclusion", "19"),
    ]
    for num, title, page in toc:
        pdf.set_font("Helvetica", "B" if not num.startswith(" ") else "", 10)
        pdf.set_text_color(50, 50, 50)
        pdf.cell(15, 7, num)
        pdf.cell(145, 7, title)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(20, 7, page, align="R")
        pdf.ln()

    # ═══════════════════════════════════════════
    # 1. PROBLEM STATEMENT
    # ═══════════════════════════════════════════
    pdf.add_page()
    pdf.section_title("1. Problem Statement")

    pdf.body_text(
        "When analysts receive a dataset for analysis, they face a critical challenge: the dataset may contain "
        "dozens of different quality problems - missing values, duplicates, format errors, outliers, type mismatches "
        "- spread across hundreds of columns. Manually inspecting every issue is impractical."
    )
    pdf.body_text(
        "More importantly, not all issues are equally harmful to analytical conclusions. An analyst needs to know: "
        "\"Which data problems should I fix first to prevent wrong conclusions?\""
    )

    pdf.sub_title("The Core Problem")
    pdf.body_text(
        "Without prioritization, analysts may waste time on low-impact issues while critical issues go unnoticed. "
        "This leads to wrong analytical conclusions and potentially bad business decisions."
    )

    pdf.sub_title("What This Project Solves")
    pdf.body_text(
        "This system AUTOMATICALLY profiles the dataset, DETECTS all quality issues, and then RANKS them by "
        "analytical impact - telling the analyst exactly which problems to fix first based on how much they "
        "could distort analysis results."
    )

    pdf.highlight_box(
        "KEY INSIGHT: The main output is NOT just a list of data problems. The main output is a PRIORITIZED "
        "RANKING of data quality issues scored by their potential effect on analytical results."
    )

    # ═══════════════════════════════════════════
    # 2. FINAL SOLUTION
    # ═══════════════════════════════════════════
    pdf.add_page()
    pdf.section_title("2. Final Solution & Main Output")

    pdf.body_text(
        "The system takes a raw CSV/Excel dataset as input, runs it through the automated profiling engine, "
        "applies the impact scoring algorithm, and produces a prioritized dashboard with rankings."
    )

    pdf.sub_title("What the Final Output Contains")
    pdf.add_table(
        ["Output Component", "What It Tells the Analyst"],
        [
            ["Priority Rankings Table", "Every issue ranked #1, #2, #3... by impact score"],
            ["Impact Score (0 to 1)", "How much this issue could distort analytical conclusions"],
            ["Priority Label (H/M/L)", "Quick visual classification of urgency"],
            ["Affected Records", "Exactly which rows are affected by each issue"],
            ["Recommended Actions", "What to do about each issue (impute, remove, etc.)"],
            ["Performance Metrics", "Processing time and resource usage for scalability"],
        ],
        col_widths=[60, 130],
    )

    pdf.sub_title("Example of Final Output")
    pdf.add_table(
        ["Rank", "Issue", "Column", "Score", "Priority"],
        [
            ["#1", "Missing Values", "revenue", "0.892", "HIGH"],
            ["#2", "IQR Outliers", "total_amount", "0.784", "HIGH"],
            ["#3", "Near-Duplicates", "customer_name", "0.651", "MEDIUM"],
            ["#4", "Format Inconsistency", "order_date", "0.523", "MEDIUM"],
            ["#5", "Z-Score Outliers", "age", "0.312", "LOW"],
        ],
        col_widths=[15, 45, 45, 25, 25],
    )

    pdf.highlight_box(
        "DIFFERENTIATING CONTRIBUTION: Not just finding issues, but ranking them by analytical impact. "
        "This converts hundreds of issues into a ranked action plan.",
        color=(16, 185, 129),
    )

    # ═══════════════════════════════════════════
    # 3. ARCHITECTURE
    # ═══════════════════════════════════════════
    pdf.add_page()
    pdf.section_title("3. System Architecture & Data Flow")

    pdf.sub_title("Phase 1: Data Ingestion")
    pdf.body_text("Upload CSV/Excel --> File Validation (size, format, encoding) --> Load into Pandas DataFrame --> Semantic Type Inference (numeric, categorical, datetime, boolean, text, identifier)")

    pdf.sub_title("Phase 2: Automated Profiling & Issue Detection")
    pdf.body_text("The system runs 7 parallel detection modules:")
    pdf.bullet("Column-Level Profiling (statistics, patterns, distributions)")
    pdf.bullet("Missing Value Analysis (column, row, cross-column correlation)")
    pdf.bullet("Exact Duplicate Detection (hash-based)")
    pdf.bullet("Near-Duplicate Detection (fuzzy matching with blocking)")
    pdf.bullet("Format Inconsistency Detection (pattern-based)")
    pdf.bullet("Type Incompatibility Detection (mixed-type, coercion failures)")
    pdf.bullet("Outlier Detection (IQR + Z-Score methods)")
    pdf.ln(3)

    pdf.sub_title("Phase 3: Analytical Impact Scoring")
    pdf.body_text("Each detected issue is scored using the composite formula combining affected proportion, column importance, and deviation severity. Issues are classified as High/Medium/Low priority.")

    pdf.sub_title("Phase 4: Dashboard & Reporting")
    pdf.body_text("Results displayed across 5 interactive tabs: Overview, Issue Explorer, Visualizations, Affected Records, and Priority Rankings. Reports exportable as CSV/JSON.")

    pdf.sub_title("Technology Stack")
    pdf.add_table(
        ["Component", "Technology"],
        [
            ["Dashboard / Frontend", "Streamlit"],
            ["Data Processing", "Pandas, NumPy"],
            ["Visualizations", "Plotly (interactive charts)"],
            ["Fuzzy Matching", "rapidfuzz (C++ backed, fast)"],
            ["Statistical Analysis", "SciPy"],
            ["Performance Tracking", "psutil"],
            ["File Handling", "openpyxl (Excel), xlrd"],
        ],
        col_widths=[60, 130],
    )

    # ═══════════════════════════════════════════
    # 4. ALGORITHMS
    # ═══════════════════════════════════════════
    pdf.add_page()
    pdf.section_title("4. Algorithms Used - Detailed Explanation")

    # 4.1
    pdf.sub_title("4.1 Semantic Type Inference Algorithm")
    pdf.bold_text("Purpose: Automatically determine what kind of data each column contains.")
    pdf.bold_text("File: utils/data_loader.py -> infer_semantic_types()")
    pdf.body_text("Algorithm steps:")
    pdf.bullet("Check pandas dtype of the column")
    pdf.bullet("IF values in {True, False, Yes, No} -> BOOLEAN")
    pdf.bullet("IF dtype contains 'datetime' -> DATETIME")
    pdf.bullet("IF object dtype and >80% parse as dates -> DATETIME")
    pdf.bullet("IF numeric and low uniqueness (<5%) -> CATEGORICAL")
    pdf.bullet("IF numeric and high uniqueness -> NUMERIC")
    pdf.bullet("IF string and >95% unique values -> IDENTIFIER (likely a key/ID)")
    pdf.bullet("IF string and unique <= 50 -> CATEGORICAL")
    pdf.bullet("IF string and avg length > 50 -> TEXT (free-form)")
    pdf.ln(2)
    pdf.body_text("Why it matters: The detected type determines which quality checks are applied (outlier detection only on numeric, pattern analysis only on strings) and influences column importance scoring.")

    # 4.2
    pdf.sub_title("4.2 Column-Level Profiling")
    pdf.bold_text("Purpose: Generate comprehensive statistics for every column.")
    pdf.bold_text("File: core/profiler.py -> profile_column()")
    pdf.add_table(
        ["Metric", "Formula/Method", "Applies To"],
        [
            ["Completeness", "(total - missing) / total", "All columns"],
            ["Uniqueness", "distinct_values / total", "All columns"],
            ["Mean, Median, Std", "Standard statistical measures", "Numeric"],
            ["Skewness", "E[(X-u)^3] / s^3", "Numeric"],
            ["Kurtosis", "E[(X-u)^4] / s^4 - 3", "Numeric"],
            ["Q1, Q3, IQR", "Quartile boundaries", "Numeric"],
            ["Mode & Frequency", "Most common value + count", "Categorical"],
            ["Top-N Values", "N most frequent values", "Categorical"],
            ["String Lengths", "Avg/Min/Max character length", "Text/String"],
            ["Dominant Pattern", "Regex-abstracted format", "String"],
        ],
        col_widths=[45, 80, 55],
    )

    # 4.3
    pdf.add_page()
    pdf.sub_title("4.3 Missing Value Analysis")
    pdf.bold_text("Purpose: Detect and characterize missing data patterns.")
    pdf.bold_text("File: core/missing_analyzer.py -> analyze_missing_values()")
    pdf.ln(2)

    pdf.sub_sub_title("a) Column-Level Missingness")
    pdf.code_block("missing_count = count of NULL/NaN/empty values per column\nmissing_pct = missing_count / total_rows x 100")

    pdf.sub_sub_title("b) Row-Level Missingness")
    pdf.body_text("For each row: count how many columns have missing values. Creates a distribution showing how many rows have 0, 1, 2, ... missing fields.")

    pdf.sub_sub_title("c) Cross-Column Missing Correlation")
    pdf.body_text("Creates a binary missingness matrix (1=missing, 0=present) and computes Pearson correlation between columns. High correlation (>0.5) means columns tend to be missing TOGETHER - indicating systematic data collection issues (Missing At Random pattern).")

    pdf.sub_sub_title("d) Severity Classification")
    pdf.add_table(
        ["Missing %", "Severity"],
        [
            [">= 50%", "Critical"],
            ["20-50%", "High"],
            ["5-20%", "Moderate"],
            ["0-5%", "Low"],
        ],
        col_widths=[50, 50],
    )

    # 4.4
    pdf.sub_title("4.4 Exact Duplicate Detection")
    pdf.bold_text("Purpose: Find identical rows that appear more than once.")
    pdf.bold_text("File: core/duplicate_detector.py -> detect_exact_duplicates()")
    pdf.body_text("Algorithm: Hash-based full-row comparison")
    pdf.bullet("Compute a hash for each row (all column values combined)")
    pdf.bullet("Group rows with identical hashes")
    pdf.bullet("Mark all but the first occurrence as 'duplicate'")
    pdf.bullet("Return duplicate groups (which rows are copies of each other)")
    pdf.ln(1)
    pdf.body_text("Complexity: O(N) - linear scan with hashing. Very efficient even for large datasets.")

    # 4.5
    pdf.add_page()
    pdf.sub_title("4.5 Near-Duplicate Detection (Key Algorithm)")
    pdf.bold_text("Purpose: Find records that are ALMOST identical but have small differences (typos, formatting variations, abbreviations).")
    pdf.bold_text("File: core/duplicate_detector.py -> detect_near_duplicates()")
    pdf.ln(2)

    pdf.highlight_box(
        "This is one of the most important algorithms in the project. It uses a multi-step pipeline "
        "combining blocking, field-level similarity, and weighted aggregation."
    )

    pdf.sub_sub_title("Step 1: NORMALIZE (reduces false negatives)")
    pdf.code_block('"  John  Smith " -> "john smith"      (lowercase + strip)\n"John-Smith"     -> "john smith"      (remove punctuation)\n"  JOHN   SMITH" -> "john smith"      (collapse whitespace)')

    pdf.sub_sub_title("Step 2: BLOCK (reduces O(N^2) to manageable comparisons)")
    pdf.body_text(
        "Without blocking: 100,000 rows = ~5 billion pair comparisons (too slow!). "
        "Blocking groups records by shared attribute prefix (first 3 characters of a string field). "
        "Comparisons only happen within each block, reducing to ~thousands of comparisons."
    )

    pdf.sub_sub_title("Step 3: COMPUTE Field-Level Similarity")
    pdf.add_table(
        ["Field Type", "Similarity Method", "Library"],
        [
            ["String (names, categories)", "Token Sort Ratio", "rapidfuzz"],
            ["Numeric (price, age)", "Normalized Abs Difference", "custom"],
            ["Date (order_date)", "Day-Difference Normalized", "custom"],
        ],
        col_widths=[55, 70, 55],
    )

    pdf.body_text(
        "Token Sort Ratio: Splits strings into words, sorts them alphabetically, then compares. "
        "This handles word reordering: 'Apple iPhone 15' vs 'iPhone 15 Apple' = 100% match."
    )

    pdf.sub_sub_title("Step 4: AGGREGATE Weighted Similarity")
    pdf.code_block("overall_similarity = Sum(weight_i x similarity_i) / Sum(weight_i)\n\nWeights:\n  String fields: 1.0 (most important for entity matching)\n  Numeric fields: 0.8\n  Date fields: 0.6")

    pdf.sub_sub_title("Step 5: CLASSIFY")
    pdf.code_block("IF overall_similarity >= 0.85 -> NEAR-DUPLICATE\nELSE -> NOT a duplicate")

    # 4.6
    pdf.add_page()
    pdf.sub_title("4.6 Format Inconsistency Detection")
    pdf.bold_text("Purpose: Find values that don't follow the dominant format in their column.")
    pdf.bold_text("File: core/format_checker.py -> detect_format_inconsistencies()")
    pdf.body_text("Algorithm:")
    pdf.bullet('Extract abstract pattern for each value: "2024-01-15" -> "D{4}-D{2}-D{2}"')
    pdf.bullet("Count pattern frequencies across the column")
    pdf.bullet("Identify the dominant pattern (>60% of values)")
    pdf.bullet("Flag all values with non-dominant patterns as INCONSISTENT")
    pdf.bullet("For known formats (email, phone, URL, ZIP): apply specific regex validation")
    pdf.ln(2)

    pdf.sub_sub_title("Known Format Patterns (regex-based)")
    pdf.add_table(
        ["Format", "Regex Pattern"],
        [
            ["Email", "^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$"],
            ["Phone (US)", "^\\+?1?[-.\\s]?\\(?\\d{3}\\)?[-.\\s]?\\d{3}[-.\\s]?\\d{4}$"],
            ["URL", "^https?://[^\\s]+$"],
            ["ZIP (US)", "^\\d{5}(-\\d{4})?$"],
        ],
        col_widths=[40, 150],
    )

    # 4.7
    pdf.sub_title("4.7 Data Type Incompatibility Detection")
    pdf.bold_text("Purpose: Find values that don't match the expected data type.")
    pdf.bold_text("File: core/type_checker.py -> detect_type_incompatibilities()")
    pdf.body_text("Three checks are performed:")
    pdf.bullet('MIXED TYPE CHECK: Classify each value as numeric/boolean/datetime/string. If multiple types found, flag as mixed type. E.g., column "price" has "29.99" (numeric 95%), "$29.99" (string 3%), "N/A" (string 2%).')
    pdf.bullet("NUMERIC COERCION CHECK: Try pd.to_numeric(value, errors='coerce'). Values that become NaN are coercion failures.")
    pdf.bullet("DATETIME PARSE CHECK: Try pd.to_datetime(value, errors='coerce'). Values that fail to parse are parse failures.")
    pdf.ln(2)

    # 4.8
    pdf.add_page()
    pdf.sub_title("4.8 Outlier Detection - IQR Method")
    pdf.bold_text("Purpose: Find numerical values outside the typical range using a ROBUST, NON-PARAMETRIC method.")
    pdf.bold_text("File: core/outlier_detector.py -> detect_outliers_iqr()")
    pdf.ln(2)

    pdf.body_text("IQR is preferred for skewed data because it uses medians/quartiles, which are NOT affected by extreme values.")

    pdf.sub_sub_title("Algorithm")
    pdf.code_block("Q1 = 25th percentile (value below which 25% of data falls)\nQ3 = 75th percentile (value below which 75% of data falls)\nIQR = Q3 - Q1 (spread of the middle 50% of data)\n\nLower Fence = Q1 - 1.5 x IQR\nUpper Fence = Q3 + 1.5 x IQR\n\nOUTLIER if value < Lower Fence OR value > Upper Fence")

    pdf.sub_sub_title("Example")
    pdf.code_block("Data: [10, 12, 14, 15, 16, 18, 20, 22, 24, 100]\nQ1 = 13, Q3 = 21, IQR = 8\nLower Fence = 13 - 12 = 1\nUpper Fence = 21 + 12 = 33\n-> Value 100 is an OUTLIER (100 > 33)")

    # 4.9
    pdf.sub_title("4.9 Outlier Detection - Z-Score Method")
    pdf.bold_text("Purpose: Find values statistically far from the mean, assuming NORMALLY DISTRIBUTED data.")
    pdf.bold_text("File: core/outlier_detector.py -> detect_outliers_zscore()")
    pdf.ln(2)

    pdf.sub_sub_title("Algorithm")
    pdf.code_block("mu (mean) = average of all values\nsigma (std) = standard deviation\n\nZ-Score = (X - mu) / sigma\n\nOUTLIER if |Z| > 3.0\n(value is more than 3 standard deviations from the mean)")

    pdf.sub_sub_title("Why Both Methods?")
    pdf.add_table(
        ["Method", "Strengths", "Weaknesses"],
        [
            ["IQR", "Works on skewed data; robust", "Less sensitive for normal data"],
            ["Z-Score", "Rigorous for normal data", "Breaks down with skewed data"],
        ],
        col_widths=[30, 80, 80],
    )
    pdf.body_text("Using BOTH together provides comprehensive outlier detection regardless of distribution shape.")

    # 4.10
    pdf.add_page()
    pdf.sub_title("4.10 Analytical Impact Scoring (Core Innovation)")
    pdf.bold_text("Purpose: Score every detected issue based on how much it could distort analytical conclusions.")
    pdf.bold_text("File: core/impact_scorer.py -> score_all_issues()")
    pdf.ln(2)

    pdf.highlight_box(
        "This is the DIFFERENTIATING CONTRIBUTION of this capstone - the algorithm that makes this system "
        "more than just a profiling tool.",
        color=(239, 68, 68),
    )

    pdf.sub_sub_title("The Impact Score Formula")
    pdf.ln(2)
    pdf.code_block("Impact Score = w1 x P + w2 x I + w3 x D\n\nWhere:\n  P = Affected Proportion  (0 to 1)  |  weight w1 = 0.35\n  I = Column Importance    (0 to 1)  |  weight w2 = 0.40\n  D = Deviation Severity   (0 to 1)  |  weight w3 = 0.25\n\nResult: Score between 0 (no impact) and 1 (maximum impact)")

    pdf.sub_sub_title("Component 1: Affected Proportion (P) - weight 0.35")
    pdf.code_block("P = number_of_affected_records / total_records\n\nExample: 5,000 missing values in 100,000 rows -> P = 0.05")
    pdf.body_text("Logic: An issue affecting 50% of records is more impactful than one affecting 1%.")

    pdf.sub_sub_title("Component 2: Column Importance (I) - weight 0.40 (HEAVIEST)")
    pdf.body_text("Not all columns are equal. A missing value in 'revenue' is far more damaging than in 'notes'. Column importance is assigned based on analytical role:")
    pdf.add_table(
        ["Role", "Weight", "Examples", "Why"],
        [
            ["Target Variable", "1.0", "revenue, outcome, label", "Directly corrupts results"],
            ["Key Identifier", "0.9", "customer_id, order_id", "Breaks joins/linkages"],
            ["Business-Critical", "0.8", "price, salary, amount", "Wrong KPIs"],
            ["Feature/Predictor", "0.6", "quantity, score, rating", "Reduces model accuracy"],
            ["Demographic", "0.5", "age, gender, city", "Moderate impact"],
            ["Metadata", "0.3", "timestamp, created_date", "Lower impact"],
            ["Auxiliary", "0.2", "notes, comments", "Minimal impact"],
        ],
        col_widths=[38, 18, 58, 58],
    )

    pdf.body_text("Roles are auto-assigned by matching column names to keyword patterns (e.g., names containing 'revenue' -> business_critical). Users can override via the dashboard.")

    pdf.sub_sub_title("Component 3: Deviation Severity (D) - weight 0.25")
    pdf.add_table(
        ["Issue Type", "How Deviation is Measured"],
        [
            ["Missing Values", "missingness_pct / 100"],
            ["Z-Score Outliers", "max_z_score / 10 (Z=10 -> D=1.0)"],
            ["IQR Outliers", "outlier_pct / 50"],
            ["Format Issues", "inconsistent_pct / 100"],
            ["Type Issues", "incompatible_pct / 50"],
            ["Duplicates", "duplicate_pct / 30"],
        ],
        col_widths=[55, 125],
    )

    pdf.sub_sub_title("Priority Classification")
    pdf.add_table(
        ["Impact Score", "Priority", "Meaning"],
        [
            [">= 0.70", "HIGH", "Fix immediately - likely to change conclusions"],
            ["0.40 - 0.69", "MEDIUM", "Should address - could affect results"],
            ["< 0.40", "LOW", "Monitor - minimal impact on most analyses"],
        ],
        col_widths=[35, 30, 115],
    )

    # ═══════════════════════════════════════════
    # 5. DASHBOARD TABS
    # ═══════════════════════════════════════════
    pdf.add_page()
    pdf.section_title("5. Dashboard Tabs - Functions & Algorithms")

    pdf.sub_title("5.1 Overview Tab")
    pdf.bold_text("Purpose: Instant bird's-eye view of the dataset's health.")
    pdf.add_table(
        ["Component", "Algorithm/Source", "What It Shows"],
        [
            ["KPI Cards (6)", "get_dataset_summary()", "Rows, Cols, Missing%, Complete%, Dups, Memory"],
            ["Type Pie Chart", "infer_semantic_types()", "Distribution of column types"],
            ["Completeness Bars", "profile_column()", "% completeness per column"],
            ["Profiles Table", "profile_dataset()", "Full stats: type, completeness, mean, std, skew"],
            ["Numeric Histogram", "Plotly interactive", "Distribution of any selected numeric column"],
        ],
        col_widths=[42, 55, 85],
    )

    pdf.sub_title("5.2 Issue Explorer Tab")
    pdf.bold_text("Purpose: Browse, filter, and inspect every detected issue.")
    pdf.add_table(
        ["Component", "What It Does"],
        [
            ["Multi-Filter Controls", "Filter by issue type, priority, column, min score"],
            ["Issue Cards", "Expandable cards: impact score, affected count, priority"],
            ["Scoring Breakdown", "How the score was calculated: role, weight, proportion"],
            ["Sample Rows", "Actual DataFrame rows affected by this issue"],
            ["Technical Details", "Raw parameters: fence values, z-scores, patterns"],
        ],
        col_widths=[50, 130],
    )

    pdf.sub_title("5.3 Visualizations Tab")
    pdf.bold_text("Purpose: Visual analysis through interactive charts.")
    pdf.add_table(
        ["Chart", "Type", "What It Reveals"],
        [
            ["Priority Distribution", "Bar chart", "How many H/M/L issues"],
            ["Issues by Type", "Horizontal bar", "Most prevalent issue categories"],
            ["Impact Score Histogram", "Stacked histogram", "Distribution of impact severity"],
            ["Missing Value Heatmap", "Correlation matrix", "Correlated missingness patterns"],
            ["Outlier Box Plots", "Interactive boxes", "Visual outlier identification"],
            ["Issues per Column", "Horizontal bar", "Most problematic columns"],
            ["Impact Scatter", "Bubble scatter", "Importance vs Affected % (KEY CHART)"],
        ],
        col_widths=[45, 45, 90],
    )

    pdf.add_page()
    pdf.sub_title("5.4 Affected Records Tab")
    pdf.bold_text("Purpose: Drill down into actual data rows affected by each issue.")
    pdf.add_table(
        ["Component", "What It Does"],
        [
            ["Issue Selector", "Dropdown to pick any issue from ranked list"],
            ["Summary Card", "Color-coded card with impact score + description"],
            ["Duplicate Groups", "Groups of identical rows shown side by side"],
            ["Near-Dup Pairs", "Paired rows with field-level similarity scores"],
            ["Affected Rows", "Actual DataFrame rows for other issue types"],
            ["CSV Download", "Export affected records as CSV file"],
        ],
        col_widths=[45, 145],
    )

    pdf.sub_title("5.5 Priority Rankings Tab (MAIN DELIVERABLE)")
    pdf.bold_text("Purpose: Complete ranked table of all issues with actionable recommendations.")
    pdf.add_table(
        ["Component", "What It Does"],
        [
            ["Summary Cards", "Total issues, H/M/L counts, avg impact score"],
            ["Rankings Table", "Every issue ranked by impact score, all components visible"],
            ["Action Plan", "Top 5 issues with specific remediation suggestions"],
            ["Column Roles Chart", "Bar chart of each column's importance weight"],
            ["Performance Metrics", "Processing time, memory usage, CPU per operation"],
            ["Export Buttons", "Download as CSV or JSON report"],
        ],
        col_widths=[45, 145],
    )

    # ═══════════════════════════════════════════
    # 6. PERFORMANCE TRACKING
    # ═══════════════════════════════════════════
    pdf.add_page()
    pdf.section_title("6. Performance Tracking")
    pdf.bold_text("File: utils/performance_tracker.py")
    pdf.body_text("Every profiling operation is timed and measured for scalability assessment:")
    pdf.add_table(
        ["Metric", "How It's Measured", "Why It Matters"],
        [
            ["Duration (seconds)", "time.time() before/after", "Assess processing speed"],
            ["Memory Delta (MB)", "psutil Process RSS", "Assess memory efficiency"],
            ["Peak Memory (MB)", "RSS at operation end", "Identify memory-heavy ops"],
            ["CPU %", "psutil.cpu_percent()", "Assess computational load"],
        ],
        col_widths=[45, 65, 72],
    )

    # ═══════════════════════════════════════════
    # 7. EVALUATION DATASETS
    # ═══════════════════════════════════════════
    pdf.section_title("7. Evaluation Datasets")
    pdf.body_text("Three datasets with both naturally occurring AND synthetically introduced problems:")
    pdf.add_table(
        ["Dataset", "Records", "Injected Problems"],
        [
            ["Sales", "122,900", "Missing (3-12%), duplicates (2%), near-dups (500), mixed dates, price as string, outlier amounts"],
            ["Survey", "51,050", "Missing (5-15%), duplicates (1.5%), near-dups (300), gender case mix, rating scale mix, bad ages"],
            ["Sensor", "153,750", "Missing (2-6%), dup readings (2.5%), timestamp formats, temp extremes, ERR/N/A in numerics"],
        ],
        col_widths=[25, 25, 130],
    )

    # ═══════════════════════════════════════════
    # 8. SUMMARY
    # ═══════════════════════════════════════════
    pdf.add_page()
    pdf.section_title("8. Summary & Conclusion")

    pdf.sub_title("The Complete Pipeline (11 Steps)")
    pdf.code_block(
        " 1. UPLOAD    -> User uploads CSV/Excel file\n"
        " 2. VALIDATE  -> Check file size, format, encoding\n"
        " 3. INFER     -> Detect semantic type of each column\n"
        " 4. PROFILE   -> Compute statistics for every column\n"
        " 5. DETECT    -> Run 6 detection algorithms\n"
        " 6. AGGREGATE -> Collect all issues into one list\n"
        " 7. SCORE     -> Compute Impact = 0.35*P + 0.40*I + 0.25*D\n"
        " 8. CLASSIFY  -> High (>=0.7) / Medium (>=0.4) / Low (<0.4)\n"
        " 9. RANK      -> Sort all issues by impact score\n"
        "10. DISPLAY   -> Show across 5 dashboard tabs\n"
        "11. EXPORT    -> Download rankings (CSV) and report (JSON)"
    )

    pdf.ln(5)
    pdf.highlight_box(
        "KEY TAKEAWAY: The system does NOT just find problems - any data profiling tool can do that. "
        "The innovation is the ANALYTICAL IMPACT SCORING that tells analysts WHICH problems matter most. "
        "This converts a flat list of hundreds of issues into a RANKED ACTION PLAN prioritized by "
        "potential effect on analytical results.",
        color=(139, 92, 246),
    )

    pdf.ln(5)
    pdf.sub_title("Algorithms Summary Table")
    pdf.add_table(
        ["Algorithm", "Purpose", "Type"],
        [
            ["Type Inference", "Classify column data types", "Heuristic"],
            ["Descriptive Statistics", "Profile numeric columns", "Statistical"],
            ["Pattern Extraction", "Abstract format patterns", "Regex-based"],
            ["Pearson Correlation", "Missing value co-occurrence", "Statistical"],
            ["Hash Comparison", "Exact duplicate detection", "Hash-based"],
            ["Token Sort Ratio", "Near-duplicate string matching", "Fuzzy Matching"],
            ["Blocking", "Reduce comparison space", "Optimization"],
            ["IQR Fencing", "Robust outlier detection", "Non-parametric"],
            ["Z-Score", "Parametric outlier detection", "Parametric"],
            ["Composite Scoring", "Analytical impact formula", "Weighted Scoring"],
            ["Role-Based Weighting", "Column importance assignment", "Heuristic"],
        ],
        col_widths=[45, 80, 55],
    )

    # Save
    pdf.output(OUTPUT_PATH)
    print(f"PDF saved to: {OUTPUT_PATH}")
    print(f"Size: {os.path.getsize(OUTPUT_PATH) / 1024:.0f} KB")


if __name__ == "__main__":
    generate_pdf()
