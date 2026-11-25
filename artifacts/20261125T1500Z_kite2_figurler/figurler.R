# KITE2 makale figürleri (R). Yalnız kayıtlı veri: veri/*.csv (figur_veri.py, kayıtlı sonuçlara karşı denetlenmiş),
# G-HIZ satırları (artifacts/20261125T0510Z_g_hiz_dizustu/*/rows.jsonl) ve MN5 görev süreleri (birincil/rows_kite2_v1.tsv).
# Şema çizimleri (Şekil 1) veri içermez; yalnız belgelenmiş yöntem değerlerini gösterir.
#
#   Rscript figurler.R <artifacts/20261125T1500Z_kite2_figurler yolu>
suppressPackageStartupMessages({
  library(ggplot2); library(patchwork); library(dplyr); library(readr); library(tidyr); library(scales); library(jsonlite)
})
args <- commandArgs(TRUE)
BASE <- normalizePath(args[1], winslash = "/")
VERI <- file.path(BASE, "veri"); OUT <- file.path(BASE, "cikti"); dir.create(OUT, showWarnings = FALSE)
ROOT <- normalizePath(file.path(BASE, "..", ".."), winslash = "/")
# Girdi yolu: Zenodo arşivinde (figures/ klasöründen çalışırken) arşiv düzeni, depoda artifacts/ düzeni
loc <- function(zip_rel, repo_rel) { p <- file.path(BASE, "..", zip_rel); if (file.exists(p)) normalizePath(p, winslash = "/") else file.path(ROOT, repo_rel) }
FONT <- "Arial"
MINUS <- "−"
fmt <- function(x, d = 3) gsub("-", MINUS, sprintf(paste0("%.", d, "f"), x), fixed = TRUE)
fmts <- function(x, d = 3) gsub("-", MINUS, sprintf(paste0("%+.", d, "f"), x), fixed = TRUE)

COL <- c("KITE2" = "#0072B2", "AutoDock Vina" = "#E69F00", "GNINA 1.3.3" = "#009E73", "GNINA pool rescoring" = "#CC79A7",
         "KITE-Judge (H2)" = "#56B4E9", "KITE-GA (H0)" = "#8C8C8C")

tema <- function(base = 8) {
  theme_classic(base_size = base, base_family = FONT) +
    theme(axis.line = element_line(linewidth = 0.35, colour = "black"), axis.ticks = element_line(linewidth = 0.35, colour = "black"),
          axis.text = element_text(colour = "black", size = base - 0.5), axis.title = element_text(size = base),
          plot.tag = element_text(face = "bold", size = base + 3), legend.title = element_blank(),
          legend.key.size = unit(3, "mm"), legend.text = element_text(size = base - 0.5),
          panel.grid.major.x = element_line(colour = "grey90", linewidth = 0.25), strip.background = element_blank(),
          plot.margin = margin(3, 6, 3, 3))
}

salla <- function(p, ad, w, h) {
  dir.create(file.path(OUT, "onizleme"), showWarnings = FALSE)
  ggsave(file.path(OUT, "onizleme", paste0(ad, ".png")), p, width = w, height = h, units = "in", dpi = 130, device = ragg::agg_png)
  ggsave(file.path(OUT, paste0(ad, ".pdf")), p, width = w, height = h, units = "in", device = cairo_pdf)
  ggsave(file.path(OUT, paste0(ad, ".svg")), p, width = w, height = h, units = "in", device = svglite::svglite)
  ggsave(file.path(OUT, paste0(ad, ".png")), p, width = w, height = h, units = "in", dpi = 600, device = ragg::agg_png)
  ggsave(file.path(OUT, paste0(ad, ".tiff")), p, width = w, height = h, units = "in", dpi = 600, device = ragg::agg_tiff, compression = "lzw")
  cat("yazildi", ad, "\n")
}

yo <- read_csv(file.path(VERI, "yontem_oranlari.csv"), show_col_types = FALSE)
ef <- read_csv(file.path(VERI, "eslesik_fark.csv"), show_col_types = FALSE)
ts <- read_csv(file.path(VERI, "tohum_oranlari.csv"), show_col_types = FALSE)
kt <- read_csv(file.path(VERI, "katman.csv"), show_col_types = FALSE)
um <- read_csv(file.path(VERI, "uyum_matrisi.csv"), show_col_types = FALSE)
eg <- read_csv(file.path(VERI, "rmsd_egri.csv"), show_col_types = FALSE)
gs <- read_csv(file.path(VERI, "gorev_sonuc.csv"), show_col_types = FALSE)
sc <- read_csv(file.path(VERI, "secici.csv"), show_col_types = FALSE)

# ============================ ŞEKİL 1: motor ve protokol şeması ============================
kutu <- function(x, y, w, h, txt, fill = "white", col = "black", size = 2.6, face = "plain") {
  list(annotate("rect", xmin = x - w / 2, xmax = x + w / 2, ymin = y - h / 2, ymax = y + h / 2, fill = fill, colour = col, linewidth = 0.4),
       annotate("text", x = x, y = y, label = txt, size = size, family = FONT, lineheight = 0.95, fontface = face))
}
ok <- function(x0, y0, x1, y1) annotate("segment", x = x0, y = y0, xend = x1, yend = y1, linewidth = 0.4,
                                         arrow = arrow(length = unit(1.6, "mm"), type = "closed"), colour = "black")
W <- function(s, n) paste(strwrap(s, round(n * 0.93)), collapse = "\n")
pa <- ggplot() + coord_cartesian(xlim = c(0, 100), ylim = c(0, 50), expand = FALSE) + theme_void(base_family = FONT) +
  kutu(16, 36, 25, 20, W("Inputs: prepared receptor, docking box (around the crystal ligand), query ligand. No crystal ligand coordinates are used for the search.", 27), "#F2F2F2") +
  kutu(50, 36, 25, 20, W("Crop to the neighbourhood of the box (at most 256 tokens); pocket residues condition the network.", 27)) +
  kutu(84, 36, 28, 20, W("Boltz-2 reverse diffusion with receptor coordinates held fixed (inpainting) and physical guidance; 10 samples, 30 steps.", 30), "#DCEBF6") +
  kutu(84, 11, 28, 20, W("Reject samples whose chirality or connectivity differs from the query ligand.", 30)) +
  kutu(50, 11, 25, 20, W("ChemPLP polish and 180 degree flips; select top-1; clash refinement.", 27), "#FBE5D6") +
  kutu(16, 11, 25, 20, W("Top-1 pose in the receptor frame (no superposition needed).", 27), "#F2F2F2") +
  ok(28.7, 36, 37.3, 36) + ok(62.7, 36, 69.8, 36) + ok(84, 26, 84, 21) + ok(69.8, 11, 62.7, 11) + ok(37.3, 11, 28.7, 11) +
  annotate("text", x = 50, y = 48.2, label = "Boltz-2 weights are not modified", size = 2.3, family = FONT, fontface = "italic")

etapa <- function(x, txt, fill = "white") kutu(x, 18, 17.6, 32, W(txt, 20), fill, size = 2.45)
pb <- ggplot() + coord_cartesian(xlim = c(0, 100), ylim = c(0, 36), expand = FALSE) + theme_void(base_family = FONT) +
  etapa(10, "BENCH_F: 1512 complexes (PDB, 2023-06-01 to 2026-09-30), split by sequence cluster before any KITE2 run", "#F2F2F2") +
  etapa(30, "Development slice, 228 complexes: all design, tuning, and selection") +
  etapa(50, "Engine and protocol frozen (code, configuration, split lists, gates)", "#DCEBF6") +
  etapa(70, "Locked set, 1284 complexes: evaluated once, 3 seeds, 3852 tasks", "#DCEBF6") +
  etapa(90, "Prespecified gates: accuracy vs AutoDock Vina (paired bootstrap); speed on a laptop GPU (median under 30 s)", "#FBE5D6") +
  ok(19, 18, 21, 18) + ok(39, 18, 41, 18) + ok(59, 18, 61, 18) + ok(79, 18, 81, 18)
f1 <- (pa / pb) + plot_layout(heights = c(1.15, 0.75)) + plot_annotation(tag_levels = "a") & theme(plot.tag = element_text(face = "bold", size = 11, family = FONT))
salla(f1, "Figure1_engine_protocol", 7.0, 4.6)

# ============================ ŞEKİL 2: birincil doğruluk ============================
lev <- yo$yontem[order(yo$oran)]  # alttan üste artan; en yüksek üstte
yo <- yo %>% mutate(yontem = factor(yontem, levels = lev))
p2a <- ggplot(yo, aes(oran, yontem, colour = yontem)) +
  geom_vline(xintercept = yo$oran[yo$yontem == "KITE2"], linetype = "dotted", colour = COL["KITE2"], linewidth = 0.4) +
  geom_errorbar(aes(xmin = ga_alt, xmax = ga_ust), width = 0.28, orientation = "y", linewidth = 0.5) +
  geom_point(size = 2.1) + geom_text(aes(label = fmt(oran)), nudge_y = 0.4, size = 2.3, colour = "black", family = FONT) +
  scale_colour_manual(values = COL, guide = "none") + scale_x_continuous(limits = c(0.28, 0.6), breaks = seq(0.3, 0.6, 0.1)) +
  labs(x = "Success rate (RMSD ≤ 2 Å and PB-valid)", y = NULL) + tema()
ef <- ef %>% mutate(rakip = factor(rakip, levels = setdiff(levels(yo$yontem), "KITE2")), birincil = anahtar == "vina",
                    etiket = paste0(fmts(fark), " [", fmt(ga_alt), ", ", fmt(ga_ust), "]"))
p2b <- ggplot(ef, aes(fark, rakip, colour = rakip)) +
  geom_vline(xintercept = 0, linewidth = 0.4) +
  geom_errorbar(aes(xmin = ga_alt, xmax = ga_ust), width = 0.28, orientation = "y", linewidth = 0.5) +
  geom_point(aes(shape = birincil, size = birincil)) +
  geom_text(aes(label = etiket), nudge_y = 0.42, size = 2.1, colour = "black", family = FONT) +
  scale_shape_manual(values = c(`TRUE` = 18, `FALSE` = 16), guide = "none") + scale_size_manual(values = c(`TRUE` = 3.2, `FALSE` = 2.1), guide = "none") +
  scale_colour_manual(values = COL, guide = "none") + scale_x_continuous(limits = c(-0.17, 0.25), breaks = seq(-0.1, 0.2, 0.1), labels = function(x) gsub("-", MINUS, x)) +
  labs(x = "Paired difference in success rate\n(KITE2 − comparator)", y = NULL) + tema()
tsl <- ts %>% pivot_longer(c(kite2, vina), names_to = "k", values_to = "oran") %>% mutate(k = recode(k, kite2 = "KITE2", vina = "AutoDock Vina"),
                                                                                         tohum = factor(tohum, levels = rev(ts$tohum)))
p2c <- ggplot(tsl, aes(oran, tohum)) +
  geom_line(aes(group = tohum), colour = "grey55", linewidth = 0.6) +
  geom_point(aes(colour = k), size = 2.3) +
  geom_text(data = ts, aes(x = (kite2 + vina) / 2, y = factor(tohum, levels = rev(ts$tohum)), label = paste0(fmts(kite2 - vina)) ), vjust = -1.1, size = 2.2, family = FONT, inherit.aes = FALSE) +
  scale_colour_manual(values = COL, breaks = c("KITE2", "AutoDock Vina")) + scale_x_continuous(limits = c(0.39, 0.5), breaks = seq(0.4, 0.5, 0.05)) +
  labs(x = "Success rate", y = "Seed") + tema()
gs <- gs %>% mutate(etiket = recode(sonuc, basari = "Success", ok_rmsd_2A_icinde_PB_gecersiz = "RMSD ≤ 2 Å, PB-invalid", ok_rmsd_2A_ustu = "RMSD > 2 Å",
                                    E_INPUT_MISSING = "No docking input", E_NO_VALID_SAMPLE = "No valid sample", E_RES_NUMBERING = "Residue numbering error"),
                    etiket = factor(etiket, levels = rev(etiket)), pay = gorev / sum(gorev),
                    tur = ifelse(sonuc == "basari", "ok", ifelse(sonuc %in% c("E_INPUT_MISSING", "E_NO_VALID_SAMPLE", "E_RES_NUMBERING"), "fail", "pose")))
p2d <- ggplot(gs, aes(gorev, etiket, fill = tur)) + geom_col(width = 0.68) +
  geom_text(aes(label = paste0(format(gorev, big.mark = ","), " (", sprintf("%.1f", 100 * pay), "%)")), hjust = -0.08, size = 2.2, family = FONT) +
  scale_fill_manual(values = c(ok = "#0072B2", pose = "#9DB8CC", fail = "#B0B0B0"), guide = "none") +
  scale_x_continuous(limits = c(0, 2700), breaks = c(0, 1000, 2000), labels = comma, expand = expansion(mult = c(0, 0))) +
  labs(x = "Tasks (1284 complexes × 3 seeds = 3852)", y = NULL) + tema() + theme(panel.grid.major.x = element_blank())
f2 <- (p2a | p2b) / (p2c | p2d) + plot_layout(guides = "collect") + plot_annotation(tag_levels = "a") & theme(legend.position = "bottom", plot.tag = element_text(face = "bold", size = 11, family = FONT))
salla(f2, "Figure2_accuracy", 7.0, 5.0)

# ============================ ŞEKİL 3: katmanlar ve uyum ============================
kt <- kt %>% mutate(ad = recode(katman, new_target = "New target", known_target_new_ligand = "Known target,\nnew ligand", similar = "Similar"),
                    ad = paste0(ad, "\n(n = ", n, ")"))
kt$ad <- factor(kt$ad, levels = rev(kt$ad[match(c("new_target", "known_target_new_ligand", "similar"), kt$katman)]))
ktl <- kt %>% pivot_longer(c(kite2, vina), names_to = "k", values_to = "oran") %>% mutate(k = recode(k, kite2 = "KITE2", vina = "AutoDock Vina"))
p3a <- ggplot(ktl, aes(oran, ad)) +
  geom_line(aes(group = ad), colour = "grey55", linewidth = 0.6) + geom_point(aes(colour = k), size = 2.3) +
  geom_text(aes(label = fmt(oran), colour = k, vjust = ifelse(k == "KITE2", -1.0, 2.0)), size = 2.1, family = FONT, show.legend = FALSE) +
  scale_colour_manual(values = COL, breaks = c("KITE2", "AutoDock Vina")) + scale_x_continuous(limits = c(0.38, 0.56), breaks = seq(0.4, 0.55, 0.05)) +
  labs(x = "Success rate", y = NULL) + tema()
kt <- kt %>% mutate(etiket = paste0(fmts(fark), "\n[", fmt(ga_alt), ", ", fmt(ga_ust), "]"))
p3b <- ggplot(kt, aes(fark, ad)) + geom_vline(xintercept = 0, linewidth = 0.4) +
  geom_errorbar(aes(xmin = ga_alt, xmax = ga_ust), width = 0.25, orientation = "y", linewidth = 0.5, colour = COL["KITE2"]) +
  geom_point(size = 2.2, colour = COL["KITE2"]) + geom_text(aes(label = etiket), vjust = -0.55, size = 2.1, lineheight = 0.9, family = FONT) +
  scale_x_continuous(limits = c(-0.07, 0.22), breaks = seq(-0.05, 0.2, 0.05), labels = function(x) gsub("-", MINUS, x)) +
  labs(x = "Paired difference (KITE2 − Vina)", y = NULL) + tema() + theme(axis.text.y = element_blank(), axis.line.y = element_blank(), axis.ticks.y = element_blank())
um <- um %>% mutate(txt = format(vaka, big.mark = ","), koyu = vaka > 150)
p3c <- ggplot(um, aes(kite2_basarili_tohum, vina_basarili_tohum, fill = vaka)) + geom_tile(colour = "white", linewidth = 0.8) +
  geom_text(aes(label = txt, colour = koyu), size = 2.5, family = FONT) + scale_colour_manual(values = c(`TRUE` = "white", `FALSE` = "black"), guide = "none") +
  scale_fill_gradient(low = "#EEF4F9", high = "#0B3C5D", guide = "none") + scale_x_continuous(breaks = 0:3, expand = c(0, 0)) + scale_y_continuous(breaks = 0:3, expand = c(0, 0)) +
  coord_fixed() + labs(x = "Seeds solved by KITE2 (of 3)", y = "Seeds solved by Vina (of 3)") + tema() + theme(panel.grid.major.x = element_blank())
f3 <- (p3a | p3b | p3c) + plot_layout(widths = c(1.05, 1.15, 0.9), guides = "collect") + plot_annotation(tag_levels = "a") & theme(legend.position = "bottom", plot.tag = element_text(face = "bold", size = 11, family = FONT))
salla(f3, "Figure4_strata_agreement", 7.0, 3.1)

# ============================ ŞEKİL 4: RMSD eşik eğrileri ============================
eg$yontem <- factor(eg$yontem, levels = c("KITE2", "AutoDock Vina", "GNINA 1.3.3", "GNINA pool rescoring", "KITE-Judge (H2)", "KITE-GA (H0)"))
egr <- function(crit, baslik) {
  d <- eg %>% filter(olcut == crit)
  ggplot(d, aes(esik_A, oran, colour = yontem, linewidth = yontem == "KITE2")) +
    geom_vline(xintercept = 2, linetype = "dashed", colour = "grey40", linewidth = 0.35) + geom_line() +
    scale_colour_manual(values = COL) + scale_linewidth_manual(values = c(`TRUE` = 1.0, `FALSE` = 0.55), guide = "none") +
    scale_x_continuous(limits = c(0.25, 5), breaks = 1:5) + scale_y_continuous(limits = c(0, 0.85), breaks = seq(0, 0.8, 0.1)) +
    labs(x = "RMSD threshold (Å)", y = "Success rate", subtitle = baslik) + tema() +
    theme(plot.subtitle = element_text(size = 7.5, hjust = 0), panel.grid.major.y = element_line(colour = "grey90", linewidth = 0.25))
}
f4 <- (egr("RMSD", "RMSD criterion only") | egr("RMSD+PB", "RMSD and PoseBusters-valid")) + plot_layout(guides = "collect") +
  plot_annotation(tag_levels = "a") & theme(legend.position = "bottom", plot.tag = element_text(face = "bold", size = 11, family = FONT))
salla(f4, "Figure3_rmsd_thresholds", 7.0, 3.5)

# ============================ ŞEKİL 5: havuz ve seçiciler ============================
ref <- yo %>% filter(yontem %in% c("AutoDock Vina", "GNINA 1.3.3")) %>% select(yontem, oran)
sc <- sc %>% mutate(grup = ifelse(kural == "Pool", "pool", ifelse(kural == "C0", "default", "alt")),
                    ad = factor(kural, levels = rev(c("Pool", "C1", "C2", "C3", "S2", "C0"))),
                    ad_lab = recode(as.character(ad), Pool = "Ten-sample pool\ncoverage (oracle)", C1 = "C1  highest mean\nCNN score", C2 = "C2  best CNN among\ntop-5 ChemPLP",
                                    C3 = "C3  ChemPLP and\nCNN rank sum", S2 = "S2  first\nPB-valid pose", C0 = "C0  default\n(ChemPLP top-1)"))
sc$ad_lab <- factor(sc$ad_lab, levels = unique(sc$ad_lab[order(as.integer(sc$ad))]))
p5a <- ggplot(sc, aes(oran, ad_lab)) +
  geom_vline(data = ref, aes(xintercept = oran, colour = yontem), linetype = "dashed", linewidth = 0.5, show.legend = FALSE) +
  geom_errorbar(aes(xmin = ga_alt, xmax = ga_ust, colour = grup), width = 0.28, orientation = "y", linewidth = 0.5, show.legend = FALSE) +
  geom_point(aes(colour = grup), size = 2.1, show.legend = FALSE) + geom_text(aes(label = fmt(oran)), nudge_y = 0.42, size = 2.3, family = FONT) +
  annotate("text", x = ref$oran[ref$yontem == "AutoDock Vina"] - 0.003, y = 6.62, label = "Vina", hjust = 1, size = 2.4, family = FONT, colour = COL["AutoDock Vina"]) +
  annotate("text", x = ref$oran[ref$yontem == "GNINA 1.3.3"] - 0.003, y = 6.62, label = "GNINA", hjust = 1, size = 2.4, family = FONT, colour = COL["GNINA 1.3.3"]) +
  scale_colour_manual(values = c(COL, pool = "#8C8C8C", default = "#0072B2", alt = "#5B9BD5")) +
  scale_x_continuous(limits = c(0.38, 0.62), breaks = seq(0.4, 0.6, 0.05)) + coord_cartesian(ylim = c(0.6, 6.9)) +
  labs(x = "Success rate (RMSD ≤ 2 Å and PB-valid)", y = NULL) + tema()
dd <- sc %>% filter(kural %in% c("C1", "C2", "C3", "S2")) %>% mutate(etiket = paste0(fmts(fark_C0), " [", fmt(fark_ga_alt), ", ", fmt(fark_ga_ust), "]"),
                                                                     ad_lab = factor(ad_lab, levels = levels(sc$ad_lab)[levels(sc$ad_lab) %in% ad_lab]))
p5b <- ggplot(dd, aes(fark_C0, ad_lab)) + geom_vline(xintercept = 0, linewidth = 0.4) +
  geom_errorbar(aes(xmin = fark_ga_alt, xmax = fark_ga_ust), width = 0.25, orientation = "y", linewidth = 0.5, colour = "#5B9BD5") +
  geom_point(size = 2.1, colour = "#5B9BD5") + geom_text(aes(label = etiket), nudge_y = 0.42, size = 2.1, family = FONT) +
  scale_x_continuous(limits = c(-0.008, 0.06), breaks = seq(0, 0.05, 0.01)) + scale_y_discrete(limits = levels(sc$ad_lab)) +
  labs(x = "Paired difference to C0 (success rate)", y = NULL) + tema() + theme(axis.text.y = element_blank(), axis.line.y = element_blank(), axis.ticks.y = element_blank())
f5 <- (p5a | p5b) + plot_layout(widths = c(1.15, 1)) + plot_annotation(tag_levels = "a") & theme(plot.tag = element_text(face = "bold", size = 11, family = FONT))
salla(f5, "Figure5_pool_selectors", 7.0, 3.3)

# ============================ ŞEKİL 6: hız ============================
rd <- function(p) stream_in(file(p), verbose = FALSE, flatten = TRUE)
r1 <- rd(loc("speed_laptop/kosu/rows.jsonl", "artifacts/20261125T0510Z_g_hiz_dizustu/kosu/rows.jsonl"))
r2 <- rd(loc("speed_laptop/kosu_tekrar/rows.jsonl", "artifacts/20261125T0510Z_g_hiz_dizustu/kosu_tekrar/rows.jsonl"))
stopifnot(nrow(r1) == 150, nrow(r2) == 150, setequal(r1$pdb_id, r2$pdb_id), !any(r1$no_input), !any(r2$no_input))
mn5 <- read_tsv(loc("locked_set_analysis/birincil/rows_kite2_v1.tsv", "artifacts/20261124T2150Z_holdout_analiz/birincil/rows_kite2_v1.tsv"), show_col_types = FALSE) %>%
  filter(durum != "E_INPUT_MISSING", !is.na(wall_s))
stopifnot(nrow(mn5) == 3549)
med_l <- median(r2$wall_s); med_h <- median(mn5$wall_s)
stopifnot(abs(med_l - 28.234) < 1e-3, abs(median(r1$wall_s) - 28.649) < 1e-3, abs(med_h - 17.193) < 1e-3)
ecd <- bind_rows(tibble(t = r2$wall_s, g = "Laptop RTX 4070, repeat (valid), n = 150"),
                 tibble(t = r1$wall_s, g = "Laptop RTX 4070, run 1 (invalid), n = 150"),
                 tibble(t = mn5$wall_s, g = "MN5 H100, locked-set run, n = 3549"))
ecd$g <- factor(ecd$g, levels = unique(ecd$g))
CG <- c("#0072B2", "#9DB8CC", "#7F7F7F"); names(CG) <- levels(ecd$g)
p6a <- ggplot(ecd, aes(t, colour = g, linetype = g, linewidth = g)) + stat_ecdf(geom = "step", pad = FALSE) +
  geom_vline(xintercept = 30, linetype = "dashed", linewidth = 0.4) +
  annotate("text", x = 30.6, y = 0.04, label = "30 s limit", hjust = 0, size = 2.2, family = FONT) +
  scale_colour_manual(values = CG) + scale_linetype_manual(values = c("solid", "longdash", "solid")) + scale_linewidth_manual(values = c(0.9, 0.55, 0.55)) +
  scale_x_continuous(limits = c(0, 45), breaks = seq(0, 40, 10)) + scale_y_continuous(breaks = seq(0, 1, 0.25)) +
  labs(x = "End-to-end time per task (s)", y = "Cumulative fraction of tasks") + tema() +
  theme(legend.position = "bottom", legend.direction = "vertical", legend.text = element_text(size = 6.8), legend.key.width = unit(8, "mm"))
md2 <- function(x) median(x, na.rm = TRUE)  # aşama süresi kaydı olmayan görevler (hata durumları) dışarıda
st_lap <- tibble(`Model loading` = md2(r2$timings_s.load_model),
                 `Input preparation` = md2(r2$timings_s.build) + md2(r2$timings_s.crop) + md2(r2$timings_s.featurize),
                 `Diffusion sampling` = md2(r2$timings_s.predict), `Physical final step` = md2(r2$timings_s.rescore),
                 Other = md2(r2$timings_s.verify_base) + md2(r2$timings_s.load_canonicals) + md2(r2$timings_s.filter_rank) + md2(r2$timings_s.write))
rep_h <- fromJSON(loc("locked_set_analysis/birincil/report.json", "artifacts/20261124T2150Z_holdout_analiz/birincil/report.json"))$stage_median_s
st_h <- tibble(`Model loading` = rep_h$load_model, `Input preparation` = rep_h$build + rep_h$crop + rep_h$featurize,
               `Diffusion sampling` = rep_h$predict, `Physical final step` = rep_h$rescore,
               Other = rep_h$verify_base + rep_h$load_canonicals + rep_h$filter_rank + rep_h$write)
stage <- bind_rows(mutate(st_lap, g = "Laptop\n(repeat)"), mutate(st_h, g = "H100\n(MN5)")) %>%
  pivot_longer(-g, names_to = "etap", values_to = "s") %>%
  mutate(etap = factor(etap, levels = rev(c("Model loading", "Input preparation", "Diffusion sampling", "Physical final step", "Other"))), g = factor(g, levels = c("H100\n(MN5)", "Laptop\n(repeat)")))
tot <- tibble(g = factor(c("Laptop\n(repeat)", "H100\n(MN5)"), levels = levels(stage$g)), med = c(med_l, med_h))
print(as.data.frame(stage)); print(as.data.frame(tot))
p6b <- ggplot(stage, aes(s, g, fill = etap)) + geom_col(width = 0.62, colour = "white", linewidth = 0.25) +
  geom_text(aes(label = ifelse(s >= 1.5, sprintf("%.1f", s), "")), position = position_stack(vjust = 0.5), size = 2.2, family = FONT, colour = "white") +
  geom_point(data = tot, aes(med, g), inherit.aes = FALSE, shape = 18, size = 3, colour = "black") +
  geom_text(data = tot, aes(med, g, label = paste0("median task\n", sprintf("%.1f", med), " s")), inherit.aes = FALSE, nudge_x = 1.0, hjust = 0, size = 2.1, lineheight = 0.9, family = FONT) +
  scale_fill_manual(values = c("Model loading" = "#7F7F7F", "Input preparation" = "#E69F00", "Diffusion sampling" = "#0072B2", "Physical final step" = "#D55E00", Other = "#C9C9C9"),
                    breaks = c("Model loading", "Input preparation", "Diffusion sampling", "Physical final step", "Other")) +
  scale_x_continuous(limits = c(0, 44), breaks = seq(0, 40, 10), expand = expansion(mult = c(0, 0))) +
  labs(x = "Median stage time (s)", y = NULL) + tema() + theme(legend.position = "bottom", legend.direction = "vertical", legend.text = element_text(size = 6.8), panel.grid.major.x = element_blank())
sc6 <- inner_join(select(r1, pdb_id, t1 = wall_s), select(r2, pdb_id, t2 = wall_s), by = "pdb_id")
rr <- cor(sc6$t1, sc6$t2)
p6c <- ggplot(sc6, aes(t1, t2)) + geom_abline(slope = 1, intercept = 0, linewidth = 0.4, linetype = "dashed", colour = "grey40") +
  geom_point(size = 0.9, alpha = 0.65, colour = "#0072B2", stroke = 0) +
  annotate("text", x = 6, y = 41, label = paste0("n = 150, r = ", sprintf("%.2f", rr)), hjust = 0, size = 2.3, family = FONT) +
  scale_x_continuous(limits = c(5, 45), breaks = seq(10, 40, 10)) + scale_y_continuous(limits = c(5, 45), breaks = seq(10, 40, 10)) + coord_fixed() +
  labs(x = "Run 1 time (s)", y = "Repeat time (s)") + tema()
f6 <- (p6a | p6b | p6c) + plot_layout(widths = c(1.15, 1.05, 0.8)) + plot_annotation(tag_levels = "a") & theme(plot.tag = element_text(face = "bold", size = 11, family = FONT))
salla(f6, "Figure6_speed", 7.0, 3.6)
cat("r (run1, tekrar) =", rr, "\n")

# ============================ EK ŞEKİL S1: süzgeçten geçen örnek sayısı ============================
oz <- fromJSON(file.path(VERI, "ornek_suzgec.json"))
dz <- tibble(n_valid = as.integer(names(oz$n_valid_dagilimi)), gorev = unlist(oz$n_valid_dagilimi)) %>% arrange(n_valid)
stopifnot(sum(dz$gorev) == oz$ornekleme_asamasina_ulasan_gorev, sum(dz$n_valid * dz$gorev) == oz$suzgeci_gecen_ornek)
ps1 <- ggplot(dz, aes(n_valid, gorev, fill = n_valid == 0)) + geom_col(width = 0.75) +
  geom_text(aes(label = format(gorev, big.mark = ",")), vjust = -0.35, size = 2.3, family = FONT) +
  scale_fill_manual(values = c(`FALSE` = "#0072B2", `TRUE` = "#B0B0B0"), guide = "none") +
  scale_x_continuous(breaks = 0:10) + scale_y_continuous(limits = c(0, 2900), labels = comma, expand = expansion(mult = c(0, 0.02))) +
  labs(x = "Samples passing the chirality and connectivity filter (of 10)", y = "Tasks") + tema() + theme(panel.grid.major.x = element_blank())
salla(ps1, "FigureS1_valid_samples", 4.2, 3.0)
