# KITE2 v2 publication figures (R 4.6.2, ggplot2 + patchwork).
# Strictly aligned to KOORDINATOR_KARAR.md Section A (Figures 1-6, S1, S2).
# Reads only recorded CSV/JSON/TSV/JSONL files; no hand-typed result values.
# Outputs: embedded-font PDF (cairo_pdf), SVG (svglite), 600 dpi PNG and TIFF (ragg).
# Width: 180 mm double column; Arial embedded; colorblind-safe consistent palette.
#
# Usage:
#   Rscript figurler_v2.R
#   Rscript figurler_v2.R <KITE2_repo_root>

suppressPackageStartupMessages({
  library(ggplot2)
  library(patchwork)
  library(dplyr)
  library(readr)
  library(tidyr)
  library(scales)
  library(jsonlite)
})

args <- commandArgs(TRUE)
ROOT <- if (length(args) >= 1 && nzchar(args[1])) {
  normalizePath(args[1], winslash = "/")
} else {
  normalizePath(
    "D:/BULUT_DEPO/PROJE/2026/DOCKING_ALGORITHM_PROJECT/KITE_project/KITE2",
    winslash = "/"
  )
}

# Layout: Zenodo archive (figures/, locked_set_analysis/, speed_laptop/, code/) or the original repository (artifacts/...).
# For the archive, pass the archive root:  Rscript figures/figurler_v2.R .
if (dir.exists(file.path(ROOT, "locked_set_analysis")) && dir.exists(file.path(ROOT, "speed_laptop"))) {
  VERI     <- file.path(ROOT, "figures/veri")
  HOLDOUT  <- file.path(ROOT, "locked_set_analysis")
  SPEED    <- file.path(ROOT, "speed_laptop")
  CFG_PATH <- file.path(ROOT, "code/configs/kite2_v1.json")
  OUT_BASE <- file.path(ROOT, "figures/cikti")
} else {
  VERI     <- file.path(ROOT, "artifacts/20261125T1500Z_kite2_figurler/veri")
  HOLDOUT  <- file.path(ROOT, "artifacts/20261124T2150Z_holdout_analiz")
  SPEED    <- file.path(ROOT, "artifacts/20261125T0510Z_g_hiz_dizustu")
  CFG_PATH <- file.path(ROOT, "configs/kite2_v1.json")
  OUT_BASE <- file.path(
    ROOT,
    "artifacts/20261125T2030Z_makale_v2_ortak_yazim/agy_neon_figures/cikti"
  )
}
dir.create(OUT_BASE, recursive = TRUE, showWarnings = FALSE)
dir.create(file.path(OUT_BASE, "preview"), recursive = TRUE, showWarnings = FALSE)

# ============================ Design System ============================
FONT      <- "Arial"
MINUS     <- "\u2212"
EN_DASH   <- "\u2013"
MM_PER_IN <- 25.4

fmt  <- function(x, d = 3) gsub("-", MINUS, sprintf(paste0("%.", d, "f"), x), fixed = TRUE)
fmts <- function(x, d = 3) gsub("-", MINUS, sprintf(paste0("%+.", d, "f"), x), fixed = TRUE)

# Consistent colorblind-safe method palette across all figures
COL_METHOD <- c(
  "KITE2"                = "#0072B2",
  "AutoDock Vina"        = "#D97706",
  "GNINA 1.3.3"          = "#009E73",
  "GNINA pool rescoring" = "#AA4499",
  "KITE-Judge (H2)"      = "#4EA8DE",
  "KITE-GA (H0)"         = "#737373"
)

LTY_METHOD <- c(
  "KITE2"                = "solid",
  "AutoDock Vina"        = "solid",
  "GNINA 1.3.3"          = "solid",
  "GNINA pool rescoring" = "longdash",
  "KITE-Judge (H2)"      = "dashed",
  "KITE-GA (H0)"         = "dotted"
)

LW_METHOD <- c(
  "KITE2"                = 1.10,
  "AutoDock Vina"        = 0.68,
  "GNINA 1.3.3"          = 0.70,
  "GNINA pool rescoring" = 0.68,
  "KITE-Judge (H2)"      = 0.70,
  "KITE-GA (H0)"         = 0.68
)

theme_kite <- function(base = 8.0) {
  theme_classic(base_size = base, base_family = FONT) +
    theme(
      axis.line          = element_line(linewidth = 0.38, colour = "#1E293B"),
      axis.ticks         = element_line(linewidth = 0.35, colour = "#1E293B"),
      axis.ticks.length  = unit(1.1, "mm"),
      axis.text          = element_text(colour = "#0F172A", size = base - 0.5),
      axis.title         = element_text(colour = "#0F172A", size = base),
      plot.title         = element_text(colour = "#0F172A", size = base + 0.5, face = "bold", hjust = 0, margin = margin(b = 3)),
      plot.subtitle      = element_text(colour = "#334155", size = base - 0.3, hjust = 0, margin = margin(b = 4)),
      plot.tag           = element_text(colour = "#0F172A", face = "bold", size = base + 2.5),
      legend.title       = element_blank(),
      legend.key.size    = unit(3.2, "mm"),
      legend.text        = element_text(colour = "#0F172A", size = base - 0.5),
      panel.grid.major.x = element_line(colour = "#E5E7EB", linewidth = 0.28),
      panel.grid.major.y = element_blank(),
      strip.background   = element_blank(),
      plot.margin        = margin(4, 6, 4, 4)
    )
}

save_fig <- function(plot_obj, name, w_mm = 180, h_mm = 110) {
  w_in <- w_mm / MM_PER_IN
  h_in <- h_mm / MM_PER_IN
  ggsave(file.path(OUT_BASE, "preview", paste0(name, ".png")), plot_obj,
         width = w_in, height = h_in, units = "in", dpi = 160,
         bg = "white", device = ragg::agg_png)
  ggsave(file.path(OUT_BASE, paste0(name, ".pdf")), plot_obj,
         width = w_in, height = h_in, units = "in",
         bg = "white", device = cairo_pdf)
  ggsave(file.path(OUT_BASE, paste0(name, ".svg")), plot_obj,
         width = w_in, height = h_in, units = "in",
         bg = "white", device = svglite::svglite)
  ggsave(file.path(OUT_BASE, paste0(name, ".png")), plot_obj,
         width = w_in, height = h_in, units = "in", dpi = 600,
         bg = "white", device = ragg::agg_png)
  ggsave(file.path(OUT_BASE, paste0(name, ".tiff")), plot_obj,
         width = w_in, height = h_in, units = "in", dpi = 600,
         bg = "white", device = ragg::agg_tiff, compression = "lzw")
  cat(sprintf("Wrote %-30s (%.0f x %.0f mm)\n", name, w_mm, h_mm))
}

# Deterministic 1D label repulsion guaranteeing minimum spacing
repel_1d <- function(y, min_gap, lower = -Inf, upper = Inf) {
  n <- length(y)
  if (n <= 1) return(y)
  ord <- order(y)
  ys <- y[ord]
  for (iter in 1:100) {
    moved <- FALSE
    for (i in 2:n) {
      gap <- ys[i] - ys[i - 1]
      if (gap < min_gap) {
        shift <- (min_gap - gap) / 2 + 1e-6
        ys[i - 1] <- ys[i - 1] - shift
        ys[i]     <- ys[i] + shift
        moved <- TRUE
      }
    }
    ys <- pmin(pmax(ys, lower), upper)
    if (!moved) break
  }
  out <- numeric(n)
  out[ord] <- ys
  out
}

# Rounded rectangle polygon (all 4 corners)
rrect_df <- function(xmin, xmax, ymin, ymax, rx = 1.2, ry = 1.6, n = 12) {
  rx <- min(rx, (xmax - xmin) / 3)
  ry <- min(ry, (ymax - ymin) / 3)
  a1 <- seq(0, pi / 2, length.out = n)
  a2 <- seq(pi / 2, pi, length.out = n)
  a3 <- seq(pi, 3 * pi / 2, length.out = n)
  a4 <- seq(3 * pi / 2, 2 * pi, length.out = n)
  tibble(
    x = c(xmax - rx + rx * cos(a1), xmin + rx + rx * cos(a2),
          xmin + rx + rx * cos(a3), xmax - rx + rx * cos(a4)),
    y = c(ymax - ry + ry * sin(a1), ymax - ry + ry * sin(a2),
          ymin + ry + ry * sin(a3), ymin + ry + ry * sin(a4))
  )
}

# Rounded-top header polygon (flat bottom, rounded top matching outer card radius)
rrect_top_df <- function(xmin, xmax, ymin, ymax, rx = 1.2, ry = 1.6, n = 12) {
  rx <- min(rx, (xmax - xmin) / 3)
  ry <- min(ry, (ymax - ymin) / 2)
  a1 <- seq(0, pi / 2, length.out = n)
  a2 <- seq(pi / 2, pi, length.out = n)
  tibble(
    x = c(xmax, xmax - rx + rx * cos(a1), xmin + rx + rx * cos(a2), xmin),
    y = c(ymin, ymax - ry + ry * sin(a1), ymax - ry + ry * sin(a2), ymin)
  )
}

# ============================ Load & Verify All Recorded Data ============================
yo  <- read_csv(file.path(VERI, "yontem_oranlari.csv"), show_col_types = FALSE)
ef  <- read_csv(file.path(VERI, "eslesik_fark.csv"), show_col_types = FALSE)
ts  <- read_csv(file.path(VERI, "tohum_oranlari.csv"), show_col_types = FALSE)
kt  <- read_csv(file.path(VERI, "katman.csv"), show_col_types = FALSE)
um  <- read_csv(file.path(VERI, "uyum_matrisi.csv"), show_col_types = FALSE)
eg  <- read_csv(file.path(VERI, "rmsd_egri.csv"), show_col_types = FALSE)
gs  <- read_csv(file.path(VERI, "gorev_sonuc.csv"), show_col_types = FALSE)
sc  <- read_csv(file.path(VERI, "secici.csv"), show_col_types = FALSE)
oz  <- fromJSON(file.path(VERI, "ornek_suzgec.json"))

rep_primary <- fromJSON(file.path(HOLDOUT, "birincil/report.json"))
rep_havuz   <- fromJSON(file.path(HOLDOUT, "havuz/havuz_report.json"))
rep_speed2  <- fromJSON(file.path(SPEED, "sonuc_tekrar.json"))
rep_speed1  <- fromJSON(file.path(SPEED, "sonuc_gercek.json"))
cfg_kite2   <- fromJSON(CFG_PATH)

read_jsonl <- function(path) stream_in(file(path), verbose = FALSE, flatten = TRUE)
r1_rows  <- read_jsonl(file.path(SPEED, "kosu/rows.jsonl"))
r2_rows  <- read_jsonl(file.path(SPEED, "kosu_tekrar/rows.jsonl"))
mn5_rows <- read_tsv(file.path(HOLDOUT, "birincil/rows_kite2_v1.tsv"), show_col_types = FALSE) %>%
  filter(durum != "E_INPUT_MISSING", !is.na(wall_s))

# Strict automated verification against recorded reports
stopifnot(
  rep_primary$n_cases == 1284L,
  sum(kt$n) == 1284L,
  sum(um$vaka) == 1284L,
  sum(gs$gorev) == 3852L,
  abs(yo$oran[yo$anahtar == "kite2_v1"] - rep_primary$success_pb_rate) < 1e-5,
  abs(yo$oran[yo$anahtar == "vina"] - rep_primary$G_DOGRULUK$vina) < 1e-5,
  abs(ef$fark[ef$anahtar == "vina"] - rep_primary$G_DOGRULUK$fark) < 1e-5,
  abs(sc$oran[sc$kural == "Pool"] - rep_havuz$kapsam_vaka_degeri$pb) < 1e-5,
  abs(sc$fark_C0[sc$kural == "C1"] - rep_havuz$kural$pb$C1$C0_a_gore_fark_ve_ga$diff) < 1e-5,
  oz$ornekleme_asamasina_ulasan_gorev == 3537L,
  oz$cekilen_ornek == 35370L,
  oz$suzgeci_gecen_ornek == 32439L,
  sum(unlist(rep_primary$filter_reasons_all_samples)) == 35370L,
  nrow(r1_rows) == 150L,
  nrow(r2_rows) == 150L,
  setequal(r1_rows$pdb_id, r2_rows$pdb_id),
  !any(r1_rows$no_input),
  !any(r2_rows$no_input),
  nrow(mn5_rows) == 3549L,
  abs(median(r2_rows$wall_s) - rep_speed2$ortanca_wall_s) < 1e-3,
  abs(median(r1_rows$wall_s) - rep_speed1$ortanca_wall_s) < 1e-3,
  abs(median(mn5_rows$wall_s) - rep_primary$wall_s$median) < 1e-3,
  cfg_kite2$diffusion_samples == 10L,
  cfg_kite2$sampling_steps == 30L,
  cfg_kite2$crop_max_tokens == 256L,
  cfg_kite2$crop_max_tokens_protein == 200L,
  cfg_kite2$crop_max_atoms == 2048L,
  cfg_kite2$crop_neighborhood == 10L
)
cat("All recorded-value stopifnot integrity checks PASSED.\n")

# ==============================================================================
# FIGURE 1: KITE2 geometric inference schematic and locked evaluation protocol
# ==============================================================================
build_fig1 <- function() {
  # ---- Panel a: Geometric 4-stage pipeline (abstract schematic, not measured pose) ----
  cards <- list(
    list(x0 = 0.6,  x1 = 23.0, fill = "#F8FAFC", border = "#94A3B8", hdr = "#334155",
         step = "1. Box & pocket crop"),
    list(x0 = 26.0, x1 = 49.4, fill = "#EFF6FB", border = "#0072B2", hdr = "#0072B2",
         step = "2. Fixed-receptor inpainting"),
    list(x0 = 52.4, x1 = 75.8, fill = "#FFFBEB", border = "#D97706", hdr = "#B45309",
         step = "3. Filter & ChemPLP polish"),
    list(x0 = 78.8, x1 = 99.4, fill = "#F0FDF4", border = "#009E73", hdr = "#047857",
         step = "4. Top-1 output")
  )

  pa <- ggplot() +
    coord_cartesian(xlim = c(0, 100), ylim = c(0, 56), expand = FALSE) +
    theme_void(base_family = FONT) +
    theme(plot.margin = margin(2, 3, 2, 3))

  for (cd in cards) {
    bg <- rrect_df(cd$x0, cd$x1, 1.8, 53.0, rx = 1.2, ry = 1.8)
    hd <- rrect_top_df(cd$x0, cd$x1, 44.8, 53.0, rx = 1.2, ry = 1.8)
    pa <- pa +
      geom_polygon(data = bg, aes(x, y), fill = cd$fill, colour = cd$border, linewidth = 0.45) +
      geom_polygon(data = hd, aes(x, y), fill = cd$hdr, colour = cd$hdr, linewidth = 0.25) +
      annotate("text", x = (cd$x0 + cd$x1) / 2, y = 48.9, label = cd$step,
               colour = "white", fontface = "bold", size = 2.4, family = FONT)
  }

  # Stage 1 icon: abstract geometric pocket C-shell + dashed docking box + query token glyph
  th_arc <- seq(pi * 0.22, pi * 1.48, length.out = 30)
  arc1 <- tibble(x = 11.8 + 5.3 * cos(th_arc), y = 34.4 + 5.1 * sin(th_arc))
  pa <- pa +
    geom_path(data = arc1, aes(x, y), colour = "#64748B", linewidth = 2.1, alpha = 0.28, lineend = "round") +
    geom_path(data = arc1, aes(x, y), colour = "#475569", linewidth = 0.55, lineend = "round") +
    annotate("rect", xmin = 7.6, xmax = 16.0, ymin = 30.2, ymax = 38.6,
             fill = "#0072B2", alpha = 0.06, colour = "#0072B2", linetype = "dashed", linewidth = 0.42) +
    # Abstract geometric query symbol (3 connected nodes, clearly diagrammatic)
    annotate("segment", x = 10.3, y = 34.4, xend = 12.1, yend = 35.6, colour = "#B45309", linewidth = 0.7) +
    annotate("segment", x = 12.1, y = 35.6, xend = 13.8, yend = 33.8, colour = "#B45309", linewidth = 0.7) +
    annotate("point", x = c(10.3, 12.1, 13.8), y = c(34.4, 35.6, 33.8),
             shape = 21, size = 2.0, fill = "#FDE68A", colour = "#B45309", stroke = 0.55) +
    annotate("text", x = 11.8, y = 26.8, label = "Pocket-cropped docking box",
             size = 1.98, colour = "#334155", fontface = "italic", family = FONT) +
    annotate("text", x = 11.8, y = 13.6,
             label = paste0(
               "Box from crystal ligand extent;\n",
               "no crystal ligand coords in search\n",
               "Crop: \u2264", cfg_kite2$crop_max_tokens, " tokens (\u2264",
               cfg_kite2$crop_max_tokens_protein, " protein)\n",
               "\u2264", format(cfg_kite2$crop_max_atoms, big.mark = ","), " atoms; no MSA"
             ),
             size = 2.02, colour = "#0F172A", lineheight = 1.15, family = FONT)

  # Stage 2 icon: locked anchor squares on receptor arc + noise-to-signal schematic + unmodified badge
  arc2 <- tibble(x = 37.7 + 5.3 * cos(th_arc), y = 35.2 + 4.9 * sin(th_arc))
  locks <- arc2[seq(3, 28, by = 6), ]
  set.seed(202610)
  nx <- 38.2 + rnorm(16, 0, 1.7)
  ny <- 35.2 + rnorm(16, 0, 1.5)
  badge2 <- rrect_df(28.0, 47.4, 23.0, 27.2, rx = 0.8, ry = 1.0)
  pa <- pa +
    geom_path(data = arc2, aes(x, y), colour = "#0072B2", linewidth = 1.9, alpha = 0.20, lineend = "round") +
    geom_point(data = locks, aes(x, y), shape = 15, size = 1.55, colour = "#1E3A8A") +
    annotate("point", x = nx, y = ny, size = 0.85, colour = "#4EA8DE", alpha = 0.48) +
    annotate("segment", x = 36.7, y = 35.2, xend = 38.4, yend = 36.2, colour = "#0072B2", linewidth = 0.85) +
    annotate("segment", x = 38.4, y = 36.2, xend = 40.0, yend = 34.5, colour = "#0072B2", linewidth = 0.85) +
    annotate("point", x = c(36.7, 38.4, 40.0), y = c(35.2, 36.2, 34.5),
             shape = 21, size = 2.0, fill = "#93C5FD", colour = "#0072B2", stroke = 0.6) +
    geom_polygon(data = badge2, aes(x, y), fill = "#DBEAFE", colour = "#2563EB", linewidth = 0.35) +
    annotate("text", x = 37.7, y = 25.1, label = "Boltz-2 weights unmodified",
             size = 2.12, fontface = "bold", colour = "#1E3A8A", family = FONT) +
    annotate("text", x = 37.7, y = 12.6,
             label = paste0(
               "Receptor coords fixed (inpainting)\n",
               "Physical guidance (", cfg_kite2$recycling_steps, " recycle)\n",
               cfg_kite2$sampling_steps, " reverse steps \u00b7 ", cfg_kite2$diffusion_samples, " samples\n",
               "Pocket-residue conditioning"
             ),
             size = 2.08, colour = "#0F172A", lineheight = 1.15, family = FONT)

  # Stage 3 icon: 10 samples -> filter -> 4 starts/sample (<=40 polished) -> ChemPLP top-1
  s3_y <- seq(29.6, 40.8, length.out = 10)
  s3_df <- tibble(x = 55.2, y = s3_y, pass = c(rep(TRUE, 9), FALSE))
  pa <- pa +
    geom_segment(data = filter(s3_df, pass), aes(x = x + 0.6, y = y, xend = 61.6, yend = 35.2),
                 colour = "#CBD5E1", linewidth = 0.28) +
    geom_point(data = filter(s3_df, pass), aes(x, y), size = 1.15, colour = "#0072B2") +
    geom_point(data = filter(s3_df, !pass), aes(x, y), size = 1.35, shape = 4, stroke = 0.7, colour = "#94A3B8") +
    annotate("rect", xmin = 61.4, xmax = 70.2, ymin = 30.6, ymax = 39.8,
             fill = "#FEF3C7", colour = "#D97706", linewidth = 0.42) +
    annotate("text", x = 65.8, y = 35.2, label = "4 starts / sample\n(orig + 3\u00d7180\u00b0)\n\u226440 ChemPLP",
             size = 1.85, fontface = "bold", colour = "#92400E", lineheight = 1.0, family = FONT) +
    annotate("segment", x = 70.3, y = 35.2, xend = 72.3, yend = 35.2, colour = "#92400E",
             linewidth = 0.45, arrow = arrow(length = unit(1.1, "mm"), type = "closed")) +
    annotate("point", x = 73.6, y = 35.2, shape = 18, size = 2.9, colour = "#0072B2") +
    annotate("text", x = 64.1, y = 26.8, label = "10 samples \u2192 \u226440 polished \u2192 top-1",
             size = 1.98, colour = "#92400E", fontface = "italic", family = FONT) +
    annotate("text", x = 64.1, y = 13.8,
             label = paste0(
               "Connectivity & chirality filter\n",
               "(", sprintf("%.1f%%", 100 * oz$gecen_oran), " of samples pass)\n",
               "4 starts/sample (\u226440 Nelder-Mead)\n",
               "ChemPLP top-1; clash refinement"
             ),
             size = 2.08, colour = "#0F172A", lineheight = 1.15, family = FONT)

  # Stage 4 icon: geometric pose in prepared receptor frame + XYZ axes
  arc4 <- tibble(x = 89.1 + 5.0 * cos(th_arc), y = 35.0 + 4.8 * sin(th_arc))
  pa <- pa +
    geom_path(data = arc4, aes(x, y), colour = "#047857", linewidth = 1.9, alpha = 0.22, lineend = "round") +
    geom_path(data = arc4, aes(x, y), colour = "#047857", linewidth = 0.55, lineend = "round") +
    annotate("segment", x = 87.9, y = 35.0, xend = 89.6, yend = 36.1, colour = "#0072B2", linewidth = 0.9) +
    annotate("segment", x = 89.6, y = 36.1, xend = 91.2, yend = 34.3, colour = "#0072B2", linewidth = 0.9) +
    annotate("point", x = c(87.9, 89.6, 91.2), y = c(35.0, 36.1, 34.3),
             shape = 21, size = 2.1, fill = "#0072B2", colour = "white", stroke = 0.45) +
    annotate("segment", x = 81.2, y = 29.2, xend = 84.0, yend = 29.2, colour = "#334155",
             linewidth = 0.4, arrow = arrow(length = unit(0.95, "mm"), type = "closed")) +
    annotate("segment", x = 81.2, y = 29.2, xend = 81.2, yend = 32.3, colour = "#334155",
             linewidth = 0.4, arrow = arrow(length = unit(0.95, "mm"), type = "closed")) +
    annotate("text", x = 84.7, y = 29.2, label = "x", size = 1.85, colour = "#334155", family = FONT) +
    annotate("text", x = 81.2, y = 33.3, label = "y", size = 1.85, colour = "#334155", family = FONT) +
    annotate("text", x = 89.1, y = 26.8, label = "Prepared receptor frame",
             size = 1.98, colour = "#047857", fontface = "italic", family = FONT) +
    annotate("text", x = 89.1, y = 13.6,
             label = paste0(
               "Final top-1 SDF pose\n",
               "Zero superposition needed\n",
               "Fixed-atom restoration error\n",
               "(final-step Kabsch): ", sprintf("%.3f", rep_primary$fixed_x0_rmsd_all_samples$median), " \u00c5"
             ),
             size = 2.02, colour = "#0F172A", lineheight = 1.14, family = FONT)

  # Connecting stage arrows
  arr_x <- tibble(x0 = c(23.3, 49.7, 76.1), x1 = c(25.7, 52.1, 78.5))
  pa <- pa +
    geom_segment(data = arr_x, aes(x = x0, y = 28.0, xend = x1, yend = 28.0),
                 colour = "#1E293B", linewidth = 0.65,
                 arrow = arrow(length = unit(1.7, "mm"), type = "closed"))

  # ---- Panel b: Proportional BENCH_F split, Protocol Freeze, and Prespecified Gates ----
  n_locked <- sum(kt$n)
  n_total  <- 1512L
  n_dev    <- n_total - n_locked
  stopifnot(n_dev == 228L, n_locked == 1284L)

  n_nt  <- kt$n[kt$katman == "new_target"]
  n_ktl <- kt$n[kt$katman == "known_target_new_ligand"]
  n_sim <- kt$n[kt$katman == "similar"]

  segs <- tibble(
    name = c("Development\nslice", "New target", "Known target,\nnew ligand", "Similar"),
    n    = c(n_dev, n_nt, n_ktl, n_sim),
    xmin = c(0, n_dev, n_dev + n_nt, n_dev + n_nt + n_ktl),
    xmax = c(n_dev, n_dev + n_nt, n_dev + n_nt + n_ktl, n_total),
    fill = c("#CBD5E1", "#0072B2", "#4EA8DE", "#009E73"),
    tcol = c("#0F172A", "white", "#0F172A", "white")
  ) %>%
    mutate(xmid = (xmin + xmax) / 2, lbl = paste0(name, "\nn = ", n))

  g1 <- rrect_df(0,    495,  1.2, 16.0, rx = 18, ry = 1.5)
  g2 <- rrect_df(515,  1005, 1.2, 16.0, rx = 18, ry = 1.5)
  g3 <- rrect_df(1025, 1512, 1.2, 16.0, rx = 18, ry = 1.5)

  pb <- ggplot() +
    coord_cartesian(xlim = c(-18, 1530), ylim = c(0, 48), expand = FALSE) +
    theme_void(base_family = FONT) +
    theme(plot.margin = margin(2, 3, 2, 3)) +
    annotate("text", x = 0, y = 45.2, hjust = 0,
             label = "BENCH_F (n = 1,512 complexes; PDB 2023-06-01 to 2026-09-30): sequence-cluster split before any KITE2 run",
             size = 2.4, fontface = "bold", colour = "#0F172A", family = FONT) +
    annotate("segment", x = 4, xend = n_dev - 10, y = 39.2, yend = 39.2, colour = "#64748B", linewidth = 0.45) +
    annotate("text", x = n_dev / 2, y = 41.3, label = "Dev (15.1%)", size = 2.2, fontface = "bold", colour = "#475569", family = FONT) +
    annotate("segment", x = n_dev + 14, xend = n_total - 4, y = 39.2, yend = 39.2, colour = "#0072B2", linewidth = 0.55) +
    annotate("text", x = n_dev + n_locked / 2, y = 41.3,
             label = paste0("Locked evaluation set (n = ", format(n_locked, big.mark = ","),
                            ", 84.9% \u00b7 3 seeds = ", format(n_locked * 3L, big.mark = ","), " tasks, evaluated once)"),
             size = 2.25, fontface = "bold", colour = "#0072B2", family = FONT) +
    geom_rect(data = segs, aes(xmin = xmin, xmax = xmax, ymin = 23.2, ymax = 37.2, fill = I(fill)),
              colour = "white", linewidth = 0.7) +
    geom_text(data = segs, aes(x = xmid, y = 30.2, label = lbl, colour = I(tcol)),
              size = 2.2, fontface = "bold", lineheight = 1.05, family = FONT) +
    annotate("segment", x = n_dev, xend = n_dev, y = 21.8, yend = 42.6,
             colour = "#B91C1C", linewidth = 1.15) +
    annotate("label", x = n_dev, y = 19.6, label = "PROTOCOL & ENGINE FREEZE",
             fill = "#FEF2F2", colour = "#B91C1C", fontface = "bold", size = 1.92,
             linewidth = 0.35, label.padding = unit(0.14, "lines"), family = FONT) +
    geom_polygon(data = g1, aes(x, y), fill = "#F8FAFC", colour = "#94A3B8", linewidth = 0.4) +
    annotate("text", x = 247.5, y = 12.2, label = "Development slice (n = 228)",
             size = 2.2, fontface = "bold", colour = "#334155", family = FONT) +
    annotate("text", x = 247.5, y = 6.2,
             label = "All architecture, cropping, guidance,\nand selector choices finalized here",
             size = 2.02, colour = "#475569", lineheight = 1.1, family = FONT) +
    geom_polygon(data = g2, aes(x, y), fill = "#EFF6FB", colour = "#0072B2", linewidth = 0.45) +
    annotate("text", x = 760, y = 12.2, label = "Prespecified Gate 1: Accuracy",
             size = 2.2, fontface = "bold", colour = "#0072B2", family = FONT) +
    annotate("text", x = 760, y = 6.2,
             label = "RMSD \u2264 2 \u00c5 & PB-valid vs AutoDock Vina\nPaired bootstrap 95% CI lower bound > 0",
             size = 2.02, colour = "#0F172A", lineheight = 1.1, family = FONT) +
    geom_polygon(data = g3, aes(x, y), fill = "#FFFBEB", colour = "#D97706", linewidth = 0.45) +
    annotate("text", x = 1268.5, y = 12.2, label = "Prespecified Gate 2: Speed",
             size = 2.2, fontface = "bold", colour = "#B45309", family = FONT) +
    annotate("text", x = 1268.5, y = 6.2,
             label = paste0("RTX 4070 Laptop GPU (n = ", rep_speed2$n_gorev, " locked cases)\n",
                            "Median end-to-end time < ", sprintf("%.0f", rep_speed2$limit_s), " s"),
             size = 2.02, colour = "#0F172A", lineheight = 1.1, family = FONT)

  (pa / pb) +
    plot_layout(heights = c(1.22, 0.96)) +
    plot_annotation(tag_levels = "a") &
    theme(plot.tag = element_text(face = "bold", size = 10.5, family = FONT, colour = "#0F172A"))
}

# ==============================================================================
# FIGURE 2: Locked-set accuracy (a: aligned forest + 3 seed dots; b: 3852 tasks)
# ==============================================================================
build_fig2 <- function() {
  lev <- yo$yontem[order(yo$oran)]
  yo_df <- yo %>%
    mutate(
      yontem = factor(yontem, levels = lev),
      y_num  = as.numeric(yontem),
      is_k2  = anahtar == "kite2_v1",
      lbl    = fmt(oran)
    )
  k2_rate <- yo_df$oran[yo_df$is_k2]
  k2_y    <- yo_df$y_num[yo_df$is_k2]

  # Individual 3-seed rates from veri/tohum_oranlari.csv with micro vertical stair-step so all 3 dots are distinct
  seed_pts <- bind_rows(
    tibble(yontem = "KITE2",         oran = ts$kite2, tohum = ts$tohum, off = c(-0.18, -0.26, -0.34)),
    tibble(yontem = "AutoDock Vina", oran = ts$vina,  tohum = ts$tohum, off = c(-0.18, -0.26, -0.34))
  ) %>%
    mutate(
      y_num = match(yontem, lev) + off
    )

  # Finite vertical gridlines spanning only the data plotting zone
  gx_a <- tibble(x = seq(0.3, 0.6, 0.1))

  p2a_left <- ggplot(yo_df, aes(oran, y_num, colour = yontem)) +
    annotate("rect", xmin = 0.275, xmax = 0.675, ymin = k2_y - 0.44, ymax = k2_y + 0.44,
             fill = "#EFF6FB", colour = NA) +
    geom_segment(data = gx_a, aes(x = x, xend = x, y = 0.45, yend = 6.38),
                 colour = "#E5E7EB", linewidth = 0.28, inherit.aes = FALSE) +
    geom_segment(x = k2_rate, xend = k2_rate, y = 0.45, yend = 6.38,
                 linetype = "dotted", colour = COL_METHOD["KITE2"], linewidth = 0.5) +
    geom_errorbar(aes(xmin = ga_alt, xmax = ga_ust), width = 0.22, orientation = "y", linewidth = 0.55) +
    geom_point(aes(size = is_k2)) +
    # Three individual seed markers tucked cleanly below KITE2 & Vina bars
    geom_point(data = seed_pts, aes(oran, y_num, colour = yontem),
               shape = 21, fill = "white", size = 1.15, stroke = 0.55, inherit.aes = FALSE) +
    # Legend key for open seed dots cleanly tucked in top-left empty header space
    annotate("point", x = 0.292, y = 6.56, shape = 21, fill = "white",
             colour = "#475569", size = 1.5, stroke = 0.6) +
    annotate("text", x = 0.305, y = 6.56, label = "3 individual seeds",
             hjust = 0, size = 1.95, fontface = "italic", colour = "#475569", family = FONT) +
    # Right-aligned numeric rate column (outside data grid)
    annotate("text", x = 0.638, y = 6.56, label = "Rate", size = 2.35, fontface = "bold",
             colour = "#334155", hjust = 0.5, family = FONT) +
    geom_text(aes(x = 0.638, label = lbl, fontface = ifelse(is_k2, "bold", "plain")),
              colour = "#0F172A", size = 2.45, hjust = 0.5, family = FONT) +
    # Finite bottom x-axis spanning strictly 0.28..0.60
    annotate("segment", x = 0.28, xend = 0.605, y = 0.45, yend = 0.45,
             colour = "#1E293B", linewidth = 0.38) +
    scale_colour_manual(values = COL_METHOD, guide = "none") +
    scale_size_manual(values = c(`TRUE` = 2.8, `FALSE` = 2.2), guide = "none") +
    scale_y_continuous(breaks = seq_along(lev), labels = lev, expand = expansion(mult = c(0, 0))) +
    scale_x_continuous(limits = c(0.275, 0.680), breaks = seq(0.3, 0.6, 0.1),
                       expand = expansion(mult = c(0, 0))) +
    coord_cartesian(ylim = c(0.45, 6.82), clip = "off") +
    labs(x = "Success rate (RMSD \u2264 2 \u00c5 & PB-valid)", y = NULL, tag = "a") +
    theme_kite(8.0) +
    theme(
      panel.grid.major.x = element_blank(),
      axis.line.x        = element_blank(),
      axis.title.x       = element_text(hjust = 0.35),
      plot.margin        = margin(5, 6, 4, 4)
    )

  # Right half of Panel a: paired difference (no panel tag; shares rows 1-to-1 with left)
  ef_full <- tibble(yontem = lev) %>%
    left_join(ef, by = c("yontem" = "rakip")) %>%
    mutate(
      yontem  = factor(yontem, levels = lev),
      y_num   = as.numeric(yontem),
      is_ref  = yontem == "KITE2",
      is_gate = !is.na(anahtar) & anahtar == "vina",
      lbl     = ifelse(
        is_ref,
        "Reference (0)",
        paste0(fmts(fark), " [", fmt(ga_alt), ", ", fmt(ga_ust), "]")
      )
    )

  vina_y <- ef_full$y_num[ef_full$is_gate]
  gx_b   <- tibble(x = c(-0.1, 0.1, 0.2))

  p2a_right <- ggplot(ef_full, aes(fark, y_num)) +
    annotate("rect", xmin = -0.195, xmax = 0.495, ymin = vina_y - 0.44, ymax = vina_y + 0.44,
             fill = "#FEF3C7", alpha = 0.72, colour = NA) +
    annotate("rect", xmin = -0.195, xmax = 0.495, ymin = k2_y - 0.44, ymax = k2_y + 0.44,
             fill = "#EFF6FB", colour = NA) +
    geom_segment(data = gx_b, aes(x = x, xend = x, y = 0.45, yend = 6.38),
                 colour = "#E5E7EB", linewidth = 0.28, inherit.aes = FALSE) +
    geom_segment(x = 0, xend = 0, y = 0.45, yend = 6.38, linewidth = 0.45, colour = "#1E293B") +
    annotate("text", x = -0.012, y = 6.56, label = "\u2190 Comparator",
             hjust = 1, size = 2.0, colour = "#475569", fontface = "italic", family = FONT) +
    annotate("text", x = 0.012, y = 6.56, label = "KITE2 higher \u2192",
             hjust = 0, size = 2.0, colour = "#0072B2", fontface = "italic", family = FONT) +
    annotate("text", x = 0.215, y = 6.56, label = "\u0394 [95% CI]",
             hjust = 0, size = 2.35, fontface = "bold", colour = "#334155", family = FONT) +
    geom_errorbar(data = filter(ef_full, !is_ref),
                  aes(xmin = ga_alt, xmax = ga_ust, colour = yontem),
                  width = 0.22, orientation = "y", linewidth = 0.55) +
    geom_point(data = filter(ef_full, !is_ref),
               aes(colour = yontem, shape = is_gate, size = is_gate)) +
    annotate("point", x = 0, y = k2_y, shape = 23, size = 2.4,
             fill = "white", colour = COL_METHOD["KITE2"], stroke = 0.8) +
    # Explicit Prespecified gate vs Descriptive role tags completely inside band with zero collision
    annotate("text", x = -0.016, y = vina_y, label = "Prespecified gate",
             hjust = 1, size = 1.95, fontface = "bold", colour = "#B45309", family = FONT) +
    annotate("text", x = -0.016, y = 1.0, label = "Descriptive",
             hjust = 1, size = 1.9, fontface = "italic", colour = "#64748B", family = FONT) +
    annotate("text", x = 0.025, y = 5.0, label = "Descriptive",
             hjust = 0, size = 1.9, fontface = "italic", colour = "#64748B", family = FONT) +
    annotate("text", x = 0.025, y = 6.0, label = "Descriptive",
             hjust = 0, size = 1.9, fontface = "italic", colour = "#64748B", family = FONT) +
    annotate("text", x = 0.025, y = 4.0, label = "Descriptive",
             hjust = 0, size = 1.9, fontface = "italic", colour = "#64748B", family = FONT) +
    # Right-hand numeric column (guaranteed zero overlap with x = 0)
    geom_text(aes(x = 0.215, label = lbl,
                  fontface = ifelse(is_gate, "bold", ifelse(is_ref, "italic", "plain")),
                  colour = ifelse(is_ref, "#0072B2", "#0F172A")),
              hjust = 0, size = 2.35, family = FONT, show.legend = FALSE) +
    annotate("segment", x = -0.155, xend = 0.205, y = 0.45, yend = 0.45,
             colour = "#1E293B", linewidth = 0.38) +
    scale_colour_manual(values = c(COL_METHOD, "#0072B2" = "#0072B2", "#0F172A" = "#0F172A"), guide = "none") +
    scale_shape_manual(values = c(`TRUE` = 18, `FALSE` = 16), guide = "none") +
    scale_size_manual(values = c(`TRUE` = 3.3, `FALSE` = 2.2), guide = "none") +
    scale_y_continuous(breaks = seq_along(lev), labels = lev, expand = expansion(mult = c(0, 0))) +
    scale_x_continuous(limits = c(-0.195, 0.495), breaks = seq(-0.1, 0.2, 0.1),
                       labels = function(x) gsub("-", MINUS, sprintf("%.1f", x)),
                       expand = expansion(mult = c(0, 0))) +
    coord_cartesian(ylim = c(0.45, 6.82), clip = "off") +
    labs(x = paste0("Paired difference (KITE2 ", MINUS, " comparator)"), y = NULL) +
    theme_kite(8.0) +
    theme(
      panel.grid.major.x = element_blank(),
      axis.line.x        = element_blank(),
      axis.text.y        = element_blank(),
      axis.ticks.y       = element_blank(),
      axis.line.y        = element_blank(),
      axis.title.x       = element_text(hjust = 0.25),
      plot.margin        = margin(5, 4, 4, 2)
    )

  # ---- Panel b: Full-width 3,852-task outcome breakdown (4 semantic color groups) ----
  gs_df <- gs %>%
    mutate(
      etiket = recode(
        sonuc,
        basari                        = "Success (RMSD \u2264 2 \u00c5 & PB-valid)",
        ok_rmsd_2A_ustu               = "Pose generated: RMSD > 2 \u00c5",
        ok_rmsd_2A_icinde_PB_gecersiz = "Pose generated: \u2264 2 \u00c5, PB-invalid",
        E_INPUT_MISSING               = "No docking input (shared across all methods)",
        E_NO_VALID_SAMPLE             = "KITE2 engine error: no valid sample",
        E_RES_NUMBERING               = "KITE2 engine error: residue numbering"
      ),
      ord_key = match(sonuc, c(
        "basari", "ok_rmsd_2A_ustu", "ok_rmsd_2A_icinde_PB_gecersiz",
        "E_INPUT_MISSING", "E_NO_VALID_SAMPLE", "E_RES_NUMBERING"
      )),
      grp = case_when(
        sonuc == "basari" ~ "Primary success",
        sonuc %in% c("ok_rmsd_2A_ustu", "ok_rmsd_2A_icinde_PB_gecersiz") ~ "Pose failed gate",
        sonuc == "E_INPUT_MISSING" ~ "Shared input gap (303)",
        TRUE ~ "KITE2 engine error (89)"
      ),
      pay = gorev / sum(gorev),
      lbl = paste0(format(gorev, big.mark = ","), " (", sprintf("%.1f%%", 100 * pay), ")")
    ) %>%
    arrange(ord_key) %>%
    mutate(etiket = factor(etiket, levels = rev(etiket)))

  COL_OUT <- c(
    "Primary success"         = "#0072B2",
    "Pose failed gate"        = "#8DB4CE",
    "Shared input gap (303)"  = "#CBD5E1",
    "KITE2 engine error (89)" = "#D55E00"
  )

  p2b <- ggplot(gs_df, aes(gorev, etiket, fill = grp)) +
    geom_col(width = 0.64) +
    geom_text(aes(label = lbl), hjust = -0.08, size = 2.35, colour = "#0F172A", family = FONT) +
    scale_fill_manual(
      values = COL_OUT,
      breaks = c("Primary success", "Pose failed gate", "Shared input gap (303)", "KITE2 engine error (89)")
    ) +
    scale_x_continuous(limits = c(0, 2320), breaks = seq(0, 2000, 500),
                       labels = comma, expand = expansion(mult = c(0, 0))) +
    labs(
      x = paste0("KITE2 locked-set tasks (1,284 complexes \u00d7 3 seeds = ",
                 format(sum(gs_df$gorev), big.mark = ","), ")"),
      y = NULL,
      tag = "b"
    ) +
    theme_kite(8.0) +
    theme(
      panel.grid.major.x = element_line(colour = "#F1F5F9", linewidth = 0.25),
      legend.position    = c(0.81, 0.28),
      legend.background  = element_rect(fill = "white", colour = "#CBD5E1", linewidth = 0.3),
      legend.key.size    = unit(2.8, "mm"),
      legend.text        = element_text(size = 7.0),
      plot.margin        = margin(6, 6, 4, 4)
    )

  top_a <- (p2a_left | p2a_right) + plot_layout(widths = c(1.02, 1.32))
  (top_a / p2b) +
    plot_layout(heights = c(1.28, 1.0)) &
    theme(plot.tag = element_text(face = "bold", size = 10.5, family = FONT, colour = "#0F172A"))
}

# ==============================================================================
# FIGURE 3: Combined RMSD+PB threshold curves (a) and PoseBusters drop (b)
# ==============================================================================
build_fig3 <- function() {
  method_levels <- c(
    "GNINA pool rescoring", "GNINA 1.3.3", "KITE-Judge (H2)",
    "KITE2", "AutoDock Vina", "KITE-GA (H0)"
  )
  eg_df <- eg %>% mutate(yontem = factor(yontem, levels = method_levels))

  # ---- Panel a: RMSD and PoseBusters-valid (0.25 to 5.0 Å) ----
  d_pb  <- eg_df %>% filter(olcut == "RMSD+PB")
  pts2a <- d_pb %>% filter(abs(esik_A - 2.0) < 1e-6)
  ends_a <- d_pb %>%
    filter(abs(esik_A - 5.0) < 1e-6) %>%
    left_join(pts2a %>% select(yontem, r2 = oran), by = "yontem") %>%
    mutate(
      y_lab = repel_1d(oran, min_gap = 0.068, lower = 0.05, upper = 0.83),
      txt   = paste0(as.character(yontem), "  (2 \u00c5: ", fmt(r2), ")"),
      is_k2 = yontem == "KITE2"
    )

  gy_a <- tibble(y = seq(0.2, 0.8, 0.2))
  gx_3 <- tibble(x = 1:5)

  p3a <- ggplot(d_pb, aes(esik_A, oran, colour = yontem, linetype = yontem, linewidth = yontem)) +
    geom_segment(data = gy_a, aes(x = 0.25, xend = 5.0, y = y, yend = y),
                 colour = "#E5E7EB", linewidth = 0.25, inherit.aes = FALSE) +
    geom_segment(data = gx_3, aes(x = x, xend = x, y = 0, yend = 0.84),
                 colour = "#E5E7EB", linewidth = 0.25, inherit.aes = FALSE) +
    geom_segment(x = 2.0, xend = 2.0, y = 0, yend = 0.84,
                 linetype = "dashed", colour = "#64748B", linewidth = 0.4) +
    geom_line() +
    geom_point(data = pts2a, aes(esik_A, oran, colour = yontem),
               shape = 21, fill = "white", size = 1.85, stroke = 0.75, inherit.aes = FALSE) +
    geom_segment(data = ends_a, aes(x = 5.04, xend = 5.18, y = oran, yend = y_lab, colour = yontem),
                 linewidth = 0.35, linetype = "solid", inherit.aes = FALSE) +
    geom_text(data = ends_a, aes(x = 5.23, y = y_lab, label = txt, colour = yontem,
                                 fontface = ifelse(is_k2, "bold", "plain")),
              hjust = 0, size = 2.28, family = FONT, inherit.aes = FALSE) +
    annotate("text", x = 2.06, y = 0.04, label = "2.0 \u00c5 primary threshold",
             hjust = 0, size = 2.15, colour = "#475569", family = FONT) +
    annotate("segment", x = 0.25, xend = 5.0, y = 0, yend = 0, colour = "#1E293B", linewidth = 0.38) +
    scale_colour_manual(values = COL_METHOD, guide = "none") +
    scale_linetype_manual(values = LTY_METHOD, guide = "none") +
    scale_linewidth_manual(values = LW_METHOD, guide = "none") +
    scale_x_continuous(limits = c(0.25, 8.05), breaks = 1:5, expand = expansion(mult = c(0.008, 0))) +
    scale_y_continuous(limits = c(0, 0.86), breaks = seq(0, 0.8, 0.2), expand = expansion(mult = c(0, 0.01))) +
    labs(
      x = NULL,
      y = "Success rate\n(RMSD & PB-valid)",
      subtitle = "Combined success rate across RMSD thresholds (seed-averaged over 1,284 complexes)"
    ) +
    theme_kite(8.0) +
    theme(
      panel.grid.major.x = element_blank(),
      axis.line.x        = element_blank(),
      plot.margin        = margin(4, 4, 3, 4)
    )

  # ---- Panel b: PoseBusters drop (RMSD-only minus RMSD+PB) ----
  pb_loss <- eg_df %>%
    select(yontem, olcut, esik_A, oran) %>%
    pivot_wider(names_from = olcut, values_from = oran) %>%
    mutate(loss = RMSD - `RMSD+PB`)
  stopifnot(all(pb_loss$loss >= -1e-9))

  pts2b <- pb_loss %>% filter(abs(esik_A - 2.0) < 1e-6)
  ends_b <- pb_loss %>%
    filter(abs(esik_A - 5.0) < 1e-6) %>%
    left_join(pts2b %>% select(yontem, l2 = loss), by = "yontem") %>%
    mutate(
      y_lab = repel_1d(loss, min_gap = 0.0074, lower = 0.004, upper = 0.059),
      txt   = paste0(as.character(yontem), "  (2 \u00c5: ", fmt(l2), ", 5 \u00c5: ", fmt(loss), ")"),
      is_k2 = yontem == "KITE2"
    )

  gy_b <- tibble(y = seq(0.02, 0.06, 0.02))

  p3b <- ggplot(pb_loss, aes(esik_A, loss, colour = yontem, linetype = yontem, linewidth = yontem)) +
    geom_segment(data = gy_b, aes(x = 0.25, xend = 5.0, y = y, yend = y),
                 colour = "#E5E7EB", linewidth = 0.25, inherit.aes = FALSE) +
    geom_segment(data = gx_3, aes(x = x, xend = x, y = 0, yend = 0.060),
                 colour = "#E5E7EB", linewidth = 0.25, inherit.aes = FALSE) +
    geom_segment(x = 2.0, xend = 2.0, y = 0, yend = 0.060,
                 linetype = "dashed", colour = "#64748B", linewidth = 0.4) +
    geom_line() +
    geom_point(data = pts2b, aes(esik_A, loss, colour = yontem),
               shape = 21, fill = "white", size = 1.85, stroke = 0.75, inherit.aes = FALSE) +
    geom_segment(data = ends_b, aes(x = 5.04, xend = 5.18, y = loss, yend = y_lab, colour = yontem),
                 linewidth = 0.35, linetype = "solid", inherit.aes = FALSE) +
    geom_text(data = ends_b, aes(x = 5.23, y = y_lab, label = txt, colour = yontem,
                                 fontface = ifelse(is_k2, "bold", "plain")),
              hjust = 0, size = 2.22, family = FONT, inherit.aes = FALSE) +
    annotate("text", x = 2.06, y = 0.056, label = "2.0 \u00c5",
             hjust = 0, size = 2.15, colour = "#475569", family = FONT) +
    annotate("segment", x = 0.25, xend = 5.0, y = 0, yend = 0, colour = "#1E293B", linewidth = 0.38) +
    scale_colour_manual(values = COL_METHOD, guide = "none") +
    scale_linetype_manual(values = LTY_METHOD, guide = "none") +
    scale_linewidth_manual(values = LW_METHOD, guide = "none") +
    scale_x_continuous(limits = c(0.25, 8.05), breaks = 1:5, expand = expansion(mult = c(0.008, 0))) +
    scale_y_continuous(limits = c(0, 0.063), breaks = seq(0, 0.06, 0.02), expand = expansion(mult = c(0, 0.01))) +
    labs(
      x = "RMSD threshold (\u00c5)",
      y = "PoseBusters drop\n(RMSD only \u2212 RMSD+PB)",
      subtitle = "Complexes passing RMSD threshold but rejected by PoseBusters (lower is cleaner)"
    ) +
    theme_kite(8.0) +
    theme(
      panel.grid.major.x = element_blank(),
      axis.line.x        = element_blank(),
      axis.title.x       = element_text(hjust = 0.33),
      plot.margin        = margin(4, 4, 4, 4)
    )

  (p3a / p3b) +
    plot_layout(heights = c(1.25, 1.0)) +
    plot_annotation(tag_levels = "a") &
    theme(plot.tag = element_text(face = "bold", size = 10.5, family = FONT, colour = "#0F172A"))
}

# ==============================================================================
# FIGURE 4: Strata dumbbell + paired diff (a) and 4x4 seed concordance matrix (b)
# ==============================================================================
build_fig4 <- function() {
  ord_s <- c("new_target", "known_target_new_ligand", "similar")
  kt_df <- kt %>%
    mutate(
      ord = match(katman, ord_s),
      ad  = recode(
        katman,
        new_target              = "New target",
        known_target_new_ligand = "Known target,\nnew ligand",
        similar                 = "Similar"
      ),
      ad_n = paste0(ad, "\n(n = ", n, ")"),
      y_num = 4 - ord,  # top=3 (New target), mid=2 (Known target, new ligand), bot=1 (Similar)
      sig   = (ga_alt > 0) | (ga_ust < 0),
      diff_lbl = paste0(fmts(fark), "\n[", fmt(ga_alt), ", ", fmt(ga_ust), "]")
    ) %>%
    arrange(ord)

  # Build dumbbell points with clean vertical micro-offset for close Known target, new ligand row
  kt_pts <- bind_rows(
    kt_df %>% transmute(katman, y_base = y_num, k = "KITE2", oran = kite2,
                        y_pt = ifelse(katman == "known_target_new_ligand", y_num + 0.14, y_num),
                        x_lbl = ifelse(katman == "known_target_new_ligand", oran - 0.008, oran + 0.008),
                        hj    = ifelse(katman == "known_target_new_ligand", 1, 0)),
    kt_df %>% transmute(katman, y_base = y_num, k = "AutoDock Vina", oran = vina,
                        y_pt = ifelse(katman == "known_target_new_ligand", y_num - 0.14, y_num),
                        x_lbl = ifelse(katman == "known_target_new_ligand", oran + 0.008, oran - 0.008),
                        hj    = ifelse(katman == "known_target_new_ligand", 0, 1))
  )

  gx_4a <- tibble(x = seq(0.40, 0.55, 0.05))
  p4a_left <- ggplot() +
    geom_segment(data = gx_4a, aes(x = x, xend = x, y = 0.50, yend = 3.45),
                 colour = "#E5E7EB", linewidth = 0.28) +
    # Connector bars (straight for well-separated rows, short diagonal/vertical for micro-offset row)
    geom_segment(data = kt_df,
                 aes(x = vina, xend = kite2,
                     y = ifelse(katman == "known_target_new_ligand", y_num - 0.14, y_num),
                     yend = ifelse(katman == "known_target_new_ligand", y_num + 0.14, y_num)),
                 colour = "#94A3B8", linewidth = 0.7) +
    geom_point(data = kt_pts, aes(oran, y_pt, colour = k), size = 2.6) +
    geom_text(data = kt_pts, aes(x = x_lbl, y = y_pt, label = fmt(oran), colour = k, hjust = hj),
              size = 2.15, fontface = "bold", family = FONT) +
    # Direct method labels above top row (New target)
    annotate("text", x = kt_df$vina[1],  y = 3.42, label = "Vina",
             colour = COL_METHOD["AutoDock Vina"], fontface = "bold", size = 2.3, family = FONT) +
    annotate("text", x = kt_df$kite2[1], y = 3.42, label = "KITE2",
             colour = COL_METHOD["KITE2"], fontface = "bold", size = 2.3, family = FONT) +
    scale_colour_manual(values = COL_METHOD, guide = "none") +
    scale_y_continuous(breaks = kt_df$y_num, labels = kt_df$ad_n, expand = expansion(mult = c(0, 0))) +
    scale_x_continuous(limits = c(0.355, 0.580), breaks = seq(0.40, 0.55, 0.05)) +
    coord_cartesian(ylim = c(0.50, 3.65), clip = "off") +
    labs(x = "Success rate", y = NULL, tag = "a") +
    theme_kite(8.0) +
    theme(
      panel.grid.major.x = element_blank(),
      plot.margin        = margin(5, 2, 4, 4)
    )

  # Seamless paired-difference half of Panel a (zero collision with x = 0 via right-hand column)
  gx_4b <- tibble(x = c(-0.05, 0.05, 0.10, 0.15, 0.20))
  p4a_right <- ggplot(kt_df, aes(fark, y_num)) +
    geom_segment(data = gx_4b, aes(x = x, xend = x, y = 0.50, yend = 3.45),
                 colour = "#E5E7EB", linewidth = 0.28, inherit.aes = FALSE) +
    geom_segment(x = 0, xend = 0, y = 0.50, yend = 3.45, colour = "#1E293B", linewidth = 0.45) +
    geom_errorbar(aes(xmin = ga_alt, xmax = ga_ust), width = 0.18, orientation = "y",
                  linewidth = 0.55, colour = COL_METHOD["KITE2"]) +
    geom_point(aes(fill = sig), shape = 21, size = 2.5, stroke = 0.8, colour = COL_METHOD["KITE2"]) +
    annotate("text", x = 0.215, y = 3.45, label = "\u0394 [95% CI]",
             hjust = 0, size = 2.25, fontface = "bold", colour = "#334155", family = FONT) +
    geom_text(aes(x = 0.215, y = y_num, label = diff_lbl,
                  fontface = ifelse(sig, "bold", "plain")),
              hjust = 0, size = 2.15, lineheight = 0.98, colour = "#0F172A", family = FONT) +
    annotate("segment", x = -0.065, xend = 0.205, y = 0.50, yend = 0.50,
             colour = "#1E293B", linewidth = 0.38) +
    scale_fill_manual(values = c(`TRUE` = COL_METHOD[["KITE2"]], `FALSE` = "white"), guide = "none") +
    scale_y_continuous(breaks = kt_df$y_num, labels = NULL, expand = expansion(mult = c(0, 0))) +
    scale_x_continuous(limits = c(-0.065, 0.395), breaks = c(0, 0.1, 0.2),
                       labels = c("0", "0.1", "0.2"),
                       expand = expansion(mult = c(0, 0))) +
    coord_cartesian(ylim = c(0.50, 3.65), clip = "off") +
    labs(x = paste0("KITE2 ", MINUS, " Vina"), y = NULL) +
    theme_kite(8.0) +
    theme(
      panel.grid.major.x = element_blank(),
      axis.line.x        = element_blank(),
      axis.line.y        = element_blank(),
      axis.ticks.y       = element_blank(),
      axis.text.y        = element_blank(),
      axis.title.x       = element_text(hjust = 0.28),
      plot.margin        = margin(5, 3, 4, 1)
    )

  # ---- Panel b: 4x4 concordance matrix with sqrt fill scale, clean broken diagonal & triangle sums ----
  n_k2_more   <- sum(um$vaka[um$kite2_basarili_tohum > um$vina_basarili_tohum])
  n_equal     <- sum(um$vaka[um$kite2_basarili_tohum == um$vina_basarili_tohum])
  n_vina_more <- sum(um$vaka[um$kite2_basarili_tohum < um$vina_basarili_tohum])
  stopifnot(n_k2_more == 307L, n_equal == 740L, n_vina_more == 237L,
            n_k2_more + n_equal + n_vina_more == 1284L)

  um_df <- um %>%
    mutate(
      txt  = format(vaka, big.mark = ","),
      koyu = sqrt(vaka) > sqrt(440) * 0.56
    )

  # Diagonal segments along y = x breaking cleanly around each cell center (0..3) so zero digits are crossed
  diag_segs <- tibble(
    x0 = c(-0.48, 0.26, 1.22, 2.22, 3.28),
    x1 = c(-0.26, 0.78, 1.78, 2.74, 3.48)
  )

  p4b <- ggplot(um_df, aes(kite2_basarili_tohum, vina_basarili_tohum, fill = vaka)) +
    geom_tile(colour = "white", linewidth = 0.9) +
    geom_segment(data = diag_segs, aes(x = x0, y = x0, xend = x1, yend = x1),
                 linetype = "dashed", colour = "#475569", linewidth = 0.45, inherit.aes = FALSE) +
    geom_text(aes(label = txt, colour = koyu), size = 2.45, fontface = "bold", family = FONT) +
    scale_colour_manual(values = c(`TRUE` = "white", `FALSE` = "#0F172A"), guide = "none") +
    scale_fill_gradient(
      low = "#F1F5F9", high = "#0B3C5D", trans = "sqrt",
      breaks = c(0, 50, 150, 300, 440),
      guide = guide_colourbar(
        title = "Complexes", title.position = "top",
        barwidth = unit(2.5, "mm"), barheight = unit(24, "mm")
      )
    ) +
    scale_x_continuous(breaks = 0:3, expand = c(0, 0)) +
    scale_y_continuous(breaks = 0:3, expand = c(0, 0)) +
    coord_fixed(clip = "off") +
    labs(
      x = "Seeds solved by KITE2 (of 3)",
      y = "Seeds solved by Vina (of 3)",
      subtitle = paste0("KITE2 > Vina: ", n_k2_more, "  |  Equal: ", n_equal,
                        "  |  Vina > KITE2: ", n_vina_more),
      tag = "b"
    ) +
    theme_kite(8.0) +
    theme(
      panel.grid.major.x = element_blank(),
      plot.subtitle      = element_text(size = 6.7, colour = "#334155", hjust = 0.5, margin = margin(b = 4)),
      legend.title       = element_text(size = 6.8, colour = "#334155", face = "bold"),
      legend.text        = element_text(size = 6.5),
      plot.margin        = margin(5, 4, 4, 4)
    )

  (p4a_left | p4a_right | p4b) +
    plot_layout(widths = c(0.92, 1.02, 1.06)) &
    theme(plot.tag = element_text(face = "bold", size = 10.5, family = FONT, colour = "#0F172A"))
}

# ==============================================================================
# FIGURE 5: Selector ladder (a) with C0-to-pool headroom band & gain forest (b)
# ==============================================================================
build_fig5 <- function() {
  vina_row  <- yo %>% filter(anahtar == "vina")
  gnina_row <- yo %>% filter(anahtar == "gnina")
  c0_rate   <- sc$oran[sc$kural == "C0"]
  pool_rate <- sc$oran[sc$kural == "Pool"]
  headroom  <- pool_rate - c0_rate

  # Build clean ladder ordered bottom-to-top per KOORDINATOR_KARAR.md Section A.5
  ladder <- bind_rows(
    tibble(
      key = "Vina", grp = "external",
      lab = "AutoDock Vina\n(docking comparator)",
      oran = vina_row$oran, ga_alt = vina_row$ga_alt, ga_ust = vina_row$ga_ust,
      fark_C0 = NA_real_, fark_ga_alt = NA_real_, fark_ga_ust = NA_real_
    ),
    sc %>% filter(kural == "C0") %>% transmute(
      key = kural, grp = "default",
      lab = "C0: KITE2 default\n(ChemPLP top-1)",
      oran, ga_alt, ga_ust, fark_C0, fark_ga_alt, fark_ga_ust
    ),
    sc %>% filter(kural == "S2") %>% transmute(
      key = kural, grp = "selector",
      lab = "S2: First PB-valid\n(KITE2 pool)",
      oran, ga_alt, ga_ust, fark_C0, fark_ga_alt, fark_ga_ust
    ),
    sc %>% filter(kural == "C3") %>% transmute(
      key = kural, grp = "selector",
      lab = "C3: Record order +\nCNN rank sum",
      oran, ga_alt, ga_ust, fark_C0, fark_ga_alt, fark_ga_ust
    ),
    sc %>% filter(kural == "C2") %>% transmute(
      key = kural, grp = "selector",
      lab = "C2: Best CNN among\nfirst 5 stored records",
      oran, ga_alt, ga_ust, fark_C0, fark_ga_alt, fark_ga_ust
    ),
    sc %>% filter(kural == "C1") %>% transmute(
      key = kural, grp = "selector",
      lab = "C1: Highest mean CNN\n(KITE2 stored pool)",
      oran, ga_alt, ga_ust, fark_C0, fark_ga_alt, fark_ga_ust
    ),
    tibble(
      key = "GNINA", grp = "external",
      lab = "GNINA 1.3.3\n(standalone docking)",
      oran = gnina_row$oran, ga_alt = gnina_row$ga_alt, ga_ust = gnina_row$ga_ust,
      fark_C0 = NA_real_, fark_ga_alt = NA_real_, fark_ga_ust = NA_real_
    ),
    sc %>% filter(kural == "Pool") %>% transmute(
      key = kural, grp = "oracle",
      lab = "KITE2 stored-pool\ncoverage (retrospective)",
      oran, ga_alt, ga_ust, fark_C0, fark_ga_alt, fark_ga_ust
    )
  ) %>%
    mutate(
      y_num = seq_len(n()),
      col_key = case_when(
        key == "Vina"  ~ "AutoDock Vina",
        key == "GNINA" ~ "GNINA 1.3.3",
        key == "C0"    ~ "KITE2",
        key == "Pool"  ~ "Oracle",
        TRUE           ~ "Selector"
      ),
      rate_lbl = fmt(oran)
    )

  COL_5 <- c(
    "KITE2"         = COL_METHOD[["KITE2"]],
    "AutoDock Vina" = COL_METHOD[["AutoDock Vina"]],
    "GNINA 1.3.3"   = COL_METHOD[["GNINA 1.3.3"]],
    "Selector"      = "#3B82F6",
    "Oracle"        = "#475569"
  )

  gx_5a <- tibble(x = seq(0.40, 0.60, 0.05))

  p5a <- ggplot(ladder, aes(oran, y_num)) +
    # Shaded selection headroom ONLY between C0 (0.463) and KITE2 pool coverage (0.558) - NO 1.00 band!
    annotate("rect", xmin = c0_rate, xmax = pool_rate, ymin = 0.45, ymax = 8.45,
             fill = "#DBEAFE", alpha = 0.42, colour = NA) +
    geom_segment(data = gx_5a, aes(x = x, xend = x, y = 0.45, yend = 8.45),
                 colour = "#E5E7EB", linewidth = 0.25, inherit.aes = FALSE) +
    geom_segment(x = c0_rate, xend = c0_rate, y = 0.45, yend = 8.45,
                 linetype = "dotted", colour = COL_METHOD["KITE2"], linewidth = 0.48) +
    geom_segment(x = pool_rate, xend = pool_rate, y = 0.45, yend = 8.45,
                 linetype = "dashed", colour = "#475569", linewidth = 0.45) +
    # Subtle horizontal dividers separating external docking arms & oracle from KITE2 selectors
    annotate("segment", x = 0.38, xend = 0.648, y = 1.5, yend = 1.5, colour = "#CBD5E1", linewidth = 0.32, linetype = "dotted") +
    annotate("segment", x = 0.38, xend = 0.648, y = 6.5, yend = 6.5, colour = "#CBD5E1", linewidth = 0.32, linetype = "dotted") +
    annotate("segment", x = 0.38, xend = 0.648, y = 7.5, yend = 7.5, colour = "#CBD5E1", linewidth = 0.32, linetype = "dotted") +
    # Headroom label cleanly centered at top of the shaded C0-to-Pool band
    annotate("text", x = (c0_rate + pool_rate) / 2, y = 8.70,
             label = paste0("Selection headroom (", fmts(headroom), ")"),
             size = 2.08, fontface = "bold", colour = "#1E40AF", family = FONT) +
    annotate("text", x = 0.628, y = 8.70, label = "Rate",
             size = 2.3, fontface = "bold", colour = "#334155", family = FONT) +
    geom_errorbar(aes(xmin = ga_alt, xmax = ga_ust, colour = col_key),
                  width = 0.24, orientation = "y", linewidth = 0.55) +
    geom_point(aes(colour = col_key, shape = grp, fill = grp), size = 2.5, stroke = 0.75) +
    geom_text(aes(x = 0.628, label = rate_lbl,
                  fontface = ifelse(key %in% c("C0", "Pool"), "bold", "plain")),
              size = 2.35, colour = "#0F172A", family = FONT) +
    annotate("segment", x = 0.38, xend = 0.602, y = 0.45, yend = 0.45, colour = "#1E293B", linewidth = 0.38) +
    scale_colour_manual(values = COL_5, guide = "none") +
    scale_shape_manual(values = c(external = 15, default = 16, selector = 16, oracle = 23), guide = "none") +
    scale_fill_manual(values = c(external = "white", default = COL_METHOD[["KITE2"]],
                                 selector = "#3B82F6", oracle = "white"), guide = "none") +
    scale_y_continuous(breaks = ladder$y_num, labels = ladder$lab, expand = expansion(mult = c(0, 0))) +
    scale_x_continuous(limits = c(0.38, 0.655), breaks = seq(0.40, 0.60, 0.05), expand = expansion(mult = c(0, 0))) +
    coord_cartesian(ylim = c(0.45, 9.0), clip = "off") +
    labs(x = "Success rate (RMSD \u2264 2 \u00c5 & PB-valid)", y = NULL, tag = "a") +
    theme_kite(8.0) +
    theme(
      panel.grid.major.x = element_blank(),
      axis.line.x        = element_blank(),
      axis.title.x       = element_text(hjust = 0.36),
      axis.text.y        = element_text(size = 7.0, lineheight = 0.95),
      plot.margin        = margin(5, 2, 4, 4)
    )

  # ---- Panel b: Paired gain over C0 (aligned 1-to-1 with ladder; right-hand CI column) ----
  b_df <- ladder %>%
    mutate(
      is_sel  = grp == "selector",
      ci_txt  = case_when(
        is_sel          ~ paste0(fmts(fark_C0), " [", fmt(fark_ga_alt), ", ", fmt(fark_ga_ust), "]"),
        key == "C0"     ~ "Reference (0)",
        key == "Pool"   ~ paste0("Retrospective bound (", fmts(headroom), ")"),
        TRUE            ~ "External docking arm"
      ),
      txt_col = case_when(
        is_sel        ~ "#0F172A",
        key == "C0"   ~ "#0072B2",
        key == "Pool" ~ "#475569",
        TRUE          ~ "#94A3B8"
      )
    )

  gx_5b <- tibble(x = seq(0.01, 0.05, 0.01))

  p5b <- ggplot(b_df, aes(fark_C0, y_num)) +
    geom_segment(data = gx_5b, aes(x = x, xend = x, y = 0.45, yend = 8.45),
                 colour = "#E5E7EB", linewidth = 0.25, inherit.aes = FALSE) +
    geom_segment(x = 0, xend = 0, y = 0.45, yend = 8.45, colour = "#1E293B", linewidth = 0.45) +
    annotate("segment", x = -0.005, xend = 0.125, y = 1.5, yend = 1.5, colour = "#CBD5E1", linewidth = 0.32, linetype = "dotted") +
    annotate("segment", x = -0.005, xend = 0.125, y = 6.5, yend = 6.5, colour = "#CBD5E1", linewidth = 0.32, linetype = "dotted") +
    annotate("segment", x = -0.005, xend = 0.125, y = 7.5, yend = 7.5, colour = "#CBD5E1", linewidth = 0.32, linetype = "dotted") +
    annotate("text", x = 0.054, y = 8.70, label = "\u0394 vs C0 [95% CI]",
             hjust = 0, size = 2.3, fontface = "bold", colour = "#334155", family = FONT) +
    geom_errorbar(data = filter(b_df, is_sel),
                  aes(xmin = fark_ga_alt, xmax = fark_ga_ust),
                  width = 0.24, orientation = "y", linewidth = 0.55, colour = "#3B82F6") +
    geom_point(data = filter(b_df, is_sel), size = 2.4, colour = "#3B82F6") +
    annotate("point", x = 0, y = b_df$y_num[b_df$key == "C0"], shape = 23, size = 2.4,
             fill = "white", colour = COL_METHOD["KITE2"], stroke = 0.8) +
    geom_text(aes(x = 0.054, y = y_num, label = ci_txt, colour = I(txt_col),
                  fontface = ifelse(is_sel, "plain", "italic")),
              hjust = 0, size = 2.25, family = FONT) +
    annotate("segment", x = -0.004, xend = 0.051, y = 0.45, yend = 0.45, colour = "#1E293B", linewidth = 0.38) +
    scale_y_continuous(breaks = ladder$y_num, labels = NULL, expand = expansion(mult = c(0, 0))) +
    scale_x_continuous(limits = c(-0.005, 0.140), breaks = c(0, 0.02, 0.04),
                       labels = c("0", "0.02", "0.04"), expand = expansion(mult = c(0, 0))) +
    coord_cartesian(ylim = c(0.45, 9.0), clip = "off") +
    labs(x = "Paired gain over C0", y = NULL, tag = "b") +
    theme_kite(8.0) +
    theme(
      panel.grid.major.x = element_blank(),
      axis.line.x        = element_blank(),
      axis.line.y        = element_blank(),
      axis.ticks.y       = element_blank(),
      axis.text.y        = element_blank(),
      axis.title.x       = element_text(hjust = 0.20),
      plot.margin        = margin(5, 4, 4, 2)
    )

  (p5a | p5b) +
    plot_layout(widths = c(1.18, 1.05)) &
    theme(plot.tag = element_text(face = "bold", size = 10.5, family = FONT, colour = "#0F172A"))
}

# ==============================================================================
# FIGURE 6: Speed gate ECDF (a) and stage medians without ghost Other (b)
# ==============================================================================
build_fig6 <- function() {
  med_lap <- median(r2_rows$wall_s)
  ci_lap  <- rep_speed2$ortanca_ga95
  med_h100 <- median(mn5_rows$wall_s)
  frac_le30 <- mean(r2_rows$wall_s <= rep_speed2$limit_s)

  ecd_df <- bind_rows(
    tibble(t = r2_rows$wall_s,  grp = "laptop"),
    tibble(t = mn5_rows$wall_s, grp = "h100")
  )

  # ---- Panel a: Laptop valid repeat ECDF + thin H100 reference ----
  p6a <- ggplot(ecd_df, aes(t, colour = grp, linetype = grp, linewidth = grp)) +
    # Soft tint above 30 s gate limit
    annotate("rect", xmin = 30, xmax = 48, ymin = 0, ymax = 1.02,
             fill = "#FEF2F2", alpha = 0.6, colour = NA) +
    geom_hline(yintercept = 0.50, linetype = "dotted", colour = "#94A3B8", linewidth = 0.35) +
    geom_vline(xintercept = 30, linetype = "dashed", colour = "#B91C1C", linewidth = 0.45) +
    stat_ecdf(geom = "step", pad = FALSE) +
    # Median dots on both curves at y = 0.50
    annotate("point", x = med_lap,  y = 0.50, size = 2.3, colour = COL_METHOD["KITE2"]) +
    annotate("point", x = med_h100, y = 0.50, size = 1.9, colour = "#64748B") +
    # 30 s gate label cleanly in open upper area left of vertical line (far from all curves)
    annotate("text", x = 29.1, y = 0.96, label = "30 s gate", hjust = 1, vjust = 1,
             size = 2.2, fontface = "bold", colour = "#B91C1C", family = FONT) +
    # Laptop callout cleanly tucked in spacious lower-right area (x = 31..47.5, y = 0.16..0.52)
    annotate("segment", x = med_lap + 0.5, xend = 31.4, y = 0.49, yend = 0.41,
             colour = COL_METHOD["KITE2"], linewidth = 0.38) +
    annotate("label", x = 31.3, y = 0.45,
             label = paste0("Laptop RTX 4070\n(valid repeat, n = ", nrow(r2_rows), ")\n",
                            "Median ", sprintf("%.2f", med_lap), " s\n",
                            "95% CI [", sprintf("%.2f", ci_lap[1]), ", ", sprintf("%.2f", ci_lap[2]), "]\n",
                            sprintf("%.0f%%", 100 * frac_le30), " of tasks \u2264 30 s"),
             hjust = 0, vjust = 1, size = 1.92, lineheight = 1.12,
             fill = "#EFF6FB", colour = "#0F172A", linewidth = 0.3,
             label.padding = unit(0.22, "lines"), family = FONT) +
    # H100 reference callout cleanly left of the H100 rise (x = 0.8..15.2)
    annotate("segment", x = med_h100 - 0.3, xend = 13.8, y = 0.56, yend = 0.66,
             colour = "#64748B", linewidth = 0.35) +
    annotate("text", x = 0.8, y = 0.82,
             label = paste0("MN5 H100 reference\n",
                            "Median ", sprintf("%.1f", med_h100), " s (n = ",
                            format(nrow(mn5_rows), big.mark = ","), ")\n",
                            "Different platform &\ntask set"),
             hjust = 0, vjust = 0.5, size = 1.95, lineheight = 1.10,
             colour = "#475569", fontface = "italic", family = FONT) +
    scale_colour_manual(values = c(laptop = COL_METHOD[["KITE2"]], h100 = "#64748B"), guide = "none") +
    scale_linetype_manual(values = c(laptop = "solid", h100 = "dashed"), guide = "none") +
    scale_linewidth_manual(values = c(laptop = 1.0, h100 = 0.55), guide = "none") +
    scale_x_continuous(limits = c(0, 48.5), breaks = seq(0, 40, 10), expand = expansion(mult = c(0.01, 0))) +
    scale_y_continuous(limits = c(0, 1.02), breaks = seq(0, 1, 0.25), expand = expansion(mult = c(0, 0))) +
    labs(x = "End-to-end time per task (s)", y = "Cumulative fraction of tasks", tag = "a") +
    theme_kite(8.0) +
    theme(
      panel.grid.major.y = element_line(colour = "#F1F5F9", linewidth = 0.25),
      plot.margin        = margin(5, 6, 4, 4)
    )

  # ---- Panel b: Stage medians (4 genuine stages, NO ghost Other) ----
  md <- function(x) median(x, na.rm = TRUE)
  st_lap <- tibble(
    platform              = "Laptop\nRTX 4070\n(n = 150)",
    `Model loading`       = md(r2_rows$timings_s.load_model),
    `Input preparation`   = md(r2_rows$timings_s.build) + md(r2_rows$timings_s.crop) + md(r2_rows$timings_s.featurize),
    `Diffusion sampling`  = md(r2_rows$timings_s.predict),
    `Physical final step` = md(r2_rows$timings_s.rescore)
  )
  rh <- rep_primary$stage_median_s
  st_h100 <- tibble(
    platform              = "MN5 H100\nreference\n(n = 3,549)",
    `Model loading`       = rh$load_model,
    `Input preparation`   = rh$build + rh$crop + rh$featurize,
    `Diffusion sampling`  = rh$predict,
    `Physical final step` = rh$rescore
  )

  stage_order <- c("Model loading", "Input preparation", "Diffusion sampling", "Physical final step")
  st_long <- bind_rows(st_lap, st_h100) %>%
    pivot_longer(-platform, names_to = "stage", values_to = "sec") %>%
    mutate(
      stage    = factor(stage, levels = rev(stage_order)),
      platform = factor(platform, levels = c("MN5 H100\nreference\n(n = 3,549)", "Laptop\nRTX 4070\n(n = 150)"))
    )

  # Compute cumulative bar ends for clean dashed connectors to end-to-end median diamonds
  bar_sums <- st_long %>%
    group_by(platform) %>%
    summarise(sum_s = sum(sec), .groups = "drop") %>%
    mutate(
      y_num = as.numeric(platform),
      med_s = ifelse(grepl("Laptop", platform), med_lap, med_h100)
    )

  # Compute exact segment midpoints for crisp inline + callout labels
  st_pos <- st_long %>%
    mutate(stage_ord = match(as.character(stage), stage_order)) %>%
    arrange(platform, stage_ord) %>%
    group_by(platform) %>%
    mutate(
      xmax  = cumsum(sec),
      xmin  = xmax - sec,
      xmid  = (xmin + xmax) / 2,
      y_num = as.numeric(platform)
    ) %>%
    ungroup()

  COL_STAGE <- c(
    "Model loading"       = "#64748B",
    "Input preparation"   = "#E69F00",
    "Diffusion sampling"  = "#0072B2",
    "Physical final step" = "#D55E00"
  )

  thin_prep <- st_pos %>% filter(stage == "Input preparation")
  thin_phys <- st_pos %>% filter(stage == "Physical final step", grepl("H100", platform))

  p6b <- ggplot(st_pos, aes(y = y_num)) +
    geom_rect(aes(xmin = xmin, xmax = xmax, ymin = y_num - 0.27, ymax = y_num + 0.27, fill = stage),
              colour = "white", linewidth = 0.35) +
    # Inline numbers on wide slices (>= 2.5 s)
    geom_text(data = filter(st_pos, sec >= 2.5),
              aes(x = xmid, y = y_num, label = sprintf("%.1f", sec)),
              colour = "white", fontface = "bold", size = 2.3, family = FONT) +
    # Clean callout ticks above thin Input preparation slices & H100 physical slice
    geom_segment(data = thin_prep, aes(x = xmid, xend = xmid, y = y_num + 0.28, yend = y_num + 0.37),
                 colour = "#B45309", linewidth = 0.35) +
    geom_text(data = thin_prep, aes(x = xmid, y = y_num + 0.41, label = paste0(sprintf("%.1f", sec), " s")),
              colour = "#B45309", size = 2.05, fontface = "bold", family = FONT) +
    geom_segment(data = thin_phys, aes(x = xmid, xend = xmid, y = y_num + 0.28, yend = y_num + 0.37),
                 colour = "#C2410C", linewidth = 0.35) +
    geom_text(data = thin_phys, aes(x = xmid, y = y_num + 0.41, label = paste0(sprintf("%.1f", sec), " s")),
              colour = "#C2410C", size = 2.05, fontface = "bold", family = FONT) +
    # Dashed connector from stacked stage sum to end-to-end task median diamond
    geom_segment(data = bar_sums, aes(x = sum_s, xend = med_s, y = y_num, yend = y_num),
                 linetype = "dotted", colour = "#0F172A", linewidth = 0.5) +
    geom_point(data = bar_sums, aes(x = med_s, y = y_num),
               shape = 18, size = 3.2, colour = "#0F172A") +
    geom_text(data = bar_sums,
              aes(x = med_s + 1.0, y = y_num, label = paste0("Median task\n", sprintf("%.1f", med_s), " s")),
              hjust = 0, size = 2.15, fontface = "bold", lineheight = 0.95, colour = "#0F172A", family = FONT) +
    annotate("text", x = 0.5, y = 0.38, hjust = 0, vjust = 0,
             label = "Diamonds: end-to-end task median\n(stage medians are non-additive; excludes process startup)",
             size = 1.92, lineheight = 1.05, fontface = "italic", colour = "#475569", family = FONT) +
    scale_fill_manual(values = COL_STAGE, breaks = stage_order) +
    scale_y_continuous(breaks = c(1, 2), labels = levels(st_long$platform), expand = expansion(mult = c(0, 0))) +
    scale_x_continuous(limits = c(0, 42), breaks = seq(0, 40, 10), expand = expansion(mult = c(0, 0))) +
    coord_cartesian(ylim = c(0.32, 2.68), clip = "off") +
    labs(x = "Median stage time (s)", y = NULL, tag = "b") +
    theme_kite(8.0) +
    theme(
      panel.grid.major.x = element_line(colour = "#F1F5F9", linewidth = 0.25),
      legend.position    = "bottom",
      legend.direction   = "horizontal",
      legend.box         = "horizontal",
      legend.key.size    = unit(2.8, "mm"),
      legend.text        = element_text(size = 6.7),
      legend.margin      = margin(t = 2),
      plot.margin        = margin(5, 4, 4, 4)
    ) +
    guides(fill = guide_legend(nrow = 2, byrow = TRUE))

  (p6a | p6b) +
    plot_layout(widths = c(1.02, 1.15)) &
    theme(plot.tag = element_text(face = "bold", size = 10.5, family = FONT, colour = "#0F172A"))
}

# ==============================================================================
# FIGURE S1: Valid samples per task (a) and 35,370-sample filter outcomes (b)
# ==============================================================================
build_figS1 <- function() {
  dz <- tibble(
    n_valid = as.integer(names(oz$n_valid_dagilimi)),
    gorev   = as.integer(unlist(oz$n_valid_dagilimi))
  ) %>%
    arrange(n_valid) %>%
    mutate(
      pct  = 100 * gorev / sum(gorev),
      fail = n_valid == 0L,
      lbl  = ifelse(n_valid %in% c(0L, 9L, 10L),
                    paste0(format(gorev, big.mark = ","), "\n(", sprintf("%.1f%%", pct), ")"),
                    as.character(gorev))
    )
  stopifnot(sum(dz$gorev) == oz$ornekleme_asamasina_ulasan_gorev,
            sum(dz$n_valid * dz$gorev) == oz$suzgeci_gecen_ornek)

  ps1a <- ggplot(dz, aes(n_valid, gorev, fill = fail)) +
    geom_col(width = 0.72) +
    geom_text(aes(x = ifelse(n_valid == 9L, 8.84, n_valid), label = lbl),
              vjust = -0.25, size = 1.95, lineheight = 0.92,
              colour = "#0F172A", family = FONT) +
    annotate("text", x = 1.2, y = 2650, hjust = 0, vjust = 1,
             label = paste0("n = ", format(sum(dz$gorev), big.mark = ","), " tasks reaching sampling\n",
                            "All 10/10 kept: ", format(dz$gorev[dz$n_valid == 10], big.mark = ","),
                            " (", sprintf("%.1f%%", dz$pct[dz$n_valid == 10]), ")\n",
                            "0/10 kept (failed): ", dz$gorev[dz$n_valid == 0],
                            " (", sprintf("%.1f%%", dz$pct[dz$n_valid == 0]), ")"),
             size = 2.15, lineheight = 1.15, colour = "#334155", family = FONT) +
    scale_fill_manual(values = c(`FALSE` = COL_METHOD[["KITE2"]], `TRUE` = "#D55E00"), guide = "none") +
    scale_x_continuous(breaks = 0:10) +
    scale_y_continuous(limits = c(0, 3100), breaks = seq(0, 3000, 1000),
                       labels = comma, expand = expansion(mult = c(0, 0))) +
    labs(x = "Valid samples passing filter per task (of 10)", y = "Tasks", tag = "a") +
    theme_kite(8.0) +
    theme(panel.grid.major.x = element_blank(), plot.margin = margin(5, 6, 4, 4))

  # ---- Panel b: Sample-level filter outcomes across all 35,370 drawn samples ----
  fr <- rep_primary$filter_reasons_all_samples
  fr_df <- tibble(
    reason = c("Passed filter", "Connectivity mismatch", "Chirality mismatch", "Double-bond stereo"),
    count  = as.integer(c(fr$ok, fr$connectivity, fr$chirality, fr$double_bond_stereo)),
    grp    = c("pass", "reject", "reject", "reject")
  ) %>%
    mutate(
      pct    = 100 * count / sum(count),
      lbl    = ifelse(pct < 0.05,
                      paste0(format(count, big.mark = ","), " (<0.01%)"),
                      paste0(format(count, big.mark = ","), " (", sprintf("%.1f%%", pct), ")")),
      reason = factor(reason, levels = rev(reason))
    )
  stopifnot(sum(fr_df$count) == 35370L,
            fr_df$count[fr_df$reason == "Passed filter"] == 32439L)

  ps1b <- ggplot(fr_df, aes(count, reason, fill = grp)) +
    geom_col(width = 0.62) +
    geom_text(aes(label = lbl), hjust = -0.06, size = 2.25, colour = "#0F172A", family = FONT) +
    scale_fill_manual(values = c(pass = COL_METHOD[["KITE2"]], reject = "#D55E00"), guide = "none") +
    scale_x_continuous(limits = c(0, 46500), breaks = seq(0, 40000, 10000),
                       labels = comma, expand = expansion(mult = c(0, 0))) +
    labs(x = paste0("Drawn diffusion samples (", format(sum(fr_df$count), big.mark = ","), " total)"),
         y = NULL, tag = "b") +
    theme_kite(8.0) +
    theme(
      panel.grid.major.x = element_line(colour = "#F1F5F9", linewidth = 0.25),
      plot.margin        = margin(5, 6, 4, 4)
    )

  (ps1a | ps1b) +
    plot_layout(widths = c(1.08, 1.02)) &
    theme(plot.tag = element_text(face = "bold", size = 10.5, family = FONT, colour = "#0F172A"))
}

# ==============================================================================
# FIGURE S2 (NEW): Laptop run 1 (invalid) vs clean repeat (valid), n = 150
# ==============================================================================
build_figS2 <- function() {
  sc2 <- inner_join(
    select(r1_rows, pdb_id, t1 = wall_s),
    select(r2_rows, pdb_id, t2 = wall_s),
    by = "pdb_id"
  )
  stopifnot(nrow(sc2) == 150L)

  r_val    <- cor(sc2$t1, sc2$t2)
  med_diff <- median(sc2$t2 - sc2$t1)
  med_r1   <- median(sc2$t1)
  med_r2   <- median(sc2$t2)
  ci_r1    <- rep_speed1$ortanca_ga95
  ci_r2    <- rep_speed2$ortanca_ga95

  # ---- Panel a: Per-task scatter (Run 1 invalid vs Repeat valid) ----
  ps2a <- ggplot(sc2, aes(t1, t2)) +
    geom_vline(xintercept = 30, linetype = "dotted", colour = "#B91C1C", linewidth = 0.38) +
    geom_hline(yintercept = 30, linetype = "dotted", colour = "#B91C1C", linewidth = 0.38) +
    geom_abline(slope = 1, intercept = 0, linetype = "dashed", colour = "#475569", linewidth = 0.45) +
    geom_point(size = 1.45, alpha = 0.68, colour = COL_METHOD["KITE2"], stroke = 0) +
    annotate("label", x = 6.5, y = 43.2, hjust = 0, vjust = 1,
             label = paste0("n = ", nrow(sc2), " paired tasks\n",
                            "Pearson r = ", sprintf("%.2f", r_val), "\n",
                            "Median \u0394 (repeat \u2212 run 1) = ", fmts(med_diff, 2), " s"),
             size = 2.15, lineheight = 1.12, fill = "white", colour = "#0F172A",
             linewidth = 0.3, label.padding = unit(0.22, "lines"), family = FONT) +
    annotate("text", x = 43.5, y = 30.8, label = "30 s", hjust = 1, size = 1.95, colour = "#B91C1C", family = FONT) +
    scale_x_continuous(limits = c(5, 45), breaks = seq(10, 40, 10)) +
    scale_y_continuous(limits = c(5, 45), breaks = seq(10, 40, 10)) +
    coord_fixed() +
    labs(x = "Run 1 time, invalid foreign load (s)", y = "Valid repeat time (s)", tag = "a") +
    theme_kite(8.0) +
    theme(
      panel.grid.major.y = element_line(colour = "#F1F5F9", linewidth = 0.25),
      plot.margin        = margin(5, 6, 4, 4)
    )

  # ---- Panel b: Paired ECDF of invalid run 1 vs clean repeat ----
  ecd_s2 <- bind_rows(
    tibble(t = sc2$t2, run = "repeat"),
    tibble(t = sc2$t1, run = "run1")
  )

  ps2b <- ggplot(ecd_s2, aes(t, colour = run, linetype = run, linewidth = run)) +
    annotate("rect", xmin = 30, xmax = 45, ymin = 0, ymax = 1.02,
             fill = "#FEF2F2", alpha = 0.55, colour = NA) +
    geom_hline(yintercept = 0.50, linetype = "dotted", colour = "#94A3B8", linewidth = 0.35) +
    geom_vline(xintercept = 30, linetype = "dashed", colour = "#B91C1C", linewidth = 0.45) +
    stat_ecdf(geom = "step", pad = FALSE) +
    annotate("text", x = 30.8, y = 0.08, label = "30 s gate", hjust = 0, vjust = 0,
             size = 2.2, fontface = "bold", colour = "#B91C1C", family = FONT) +
    # Clean direct callout box tucked in spacious top-left area
    annotate("label", x = 2.0, y = 0.92, hjust = 0, vjust = 1,
             label = paste0("Valid repeat (solid blue): ", sprintf("%.2f", med_r2), " s [",
                            sprintf("%.2f", ci_r2[1]), ", ", sprintf("%.2f", ci_r2[2]), "]\n",
                            "  Foreign-load samples: ", sprintf("%.1f%%", 100 * rep_speed2$kirli_ornek$oran), "\n",
                            "Invalid run 1 (dashed grey): ", sprintf("%.2f", med_r1), " s [",
                            sprintf("%.2f", ci_r1[1]), ", ", sprintf("%.2f", ci_r1[2]), "]\n",
                            "  Foreign-load samples: ", sprintf("%.2f%%", 100 * rep_speed1$kirli_ornek$oran), " (>5% limit)"),
             size = 2.0, lineheight = 1.15, fill = "white", colour = "#0F172A",
             linewidth = 0.3, label.padding = unit(0.25, "lines"), family = FONT) +
    scale_colour_manual(values = c(`repeat` = COL_METHOD[["KITE2"]], run1 = "#64748B"), guide = "none") +
    scale_linetype_manual(values = c(`repeat` = "solid", run1 = "longdash"), guide = "none") +
    scale_linewidth_manual(values = c(`repeat` = 0.95, run1 = 0.68), guide = "none") +
    scale_x_continuous(limits = c(0, 45), breaks = seq(0, 40, 10), expand = expansion(mult = c(0.01, 0))) +
    scale_y_continuous(limits = c(0, 1.02), breaks = seq(0, 1, 0.25), expand = expansion(mult = c(0, 0))) +
    labs(x = "End-to-end time per task (s)", y = "Cumulative fraction of tasks", tag = "b") +
    theme_kite(8.0) +
    theme(
      panel.grid.major.y = element_line(colour = "#F1F5F9", linewidth = 0.25),
      plot.margin        = margin(5, 6, 4, 4)
    )

  (ps2a | ps2b) +
    plot_layout(widths = c(0.92, 1.15)) &
    theme(plot.tag = element_text(face = "bold", size = 10.5, family = FONT, colour = "#0F172A"))
}

# ============================ Render All 8 Figures ============================
save_fig(build_fig1(),  "Figure1_engine_protocol",      w_mm = 180, h_mm = 114)
save_fig(build_fig2(),  "Figure2_accuracy",             w_mm = 180, h_mm = 122)
save_fig(build_fig3(),  "Figure3_rmsd_thresholds",      w_mm = 180, h_mm = 114)
save_fig(build_fig4(),  "Figure4_strata_agreement",     w_mm = 180, h_mm = 86)
save_fig(build_fig5(),  "Figure5_pool_selectors",       w_mm = 180, h_mm = 92)
save_fig(build_fig6(),  "Figure6_speed",                w_mm = 180, h_mm = 86)
save_fig(build_figS1(), "FigureS1_valid_samples",       w_mm = 180, h_mm = 78)
save_fig(build_figS2(), "FigureS2_laptop_repeatability", w_mm = 180, h_mm = 84)
cat("ALL 8 FIGURES RENDERED SUCCESSFULLY.\n")
