args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 1L) {
  stop("Usage: Rscript smoke_render.R OUTPUT.png")
}

required_packages <- c("ggplot2", "patchwork")
missing_packages <- required_packages[
  !vapply(required_packages, requireNamespace, logical(1), quietly = TRUE)
]
if (length(missing_packages)) {
  stop("Missing packages: ", paste(missing_packages, collapse = ", "))
}

library(ggplot2)
suppressWarnings(library(patchwork))

# Adapted from local upstream example:
# assets/R-graph-gallery/277-marginal-histogram-for-ggplot2.Rmd
# https://r-graph-gallery.com/277-marginal-histogram-for-ggplot2.html

species_colors <- c(
  setosa = "#1B9E77",
  versicolor = "#D95F02",
  virginica = "#7570B3"
)

main_plot <- ggplot(
  iris,
  aes(Sepal.Length, Sepal.Width, color = Species, shape = Species)
) +
  geom_point(size = 2.8, alpha = 0.82) +
  scale_color_manual(values = species_colors) +
  labs(
    title = "Iris sepal dimensions",
    subtitle = "Marginal histograms show each distribution by species",
    x = "Sepal length (cm)",
    y = "Sepal width (cm)"
  ) +
  theme_minimal(base_size = 12) +
  theme(panel.grid.minor = element_blank())

top_histogram <- ggplot(iris, aes(Sepal.Length, fill = Species)) +
  geom_histogram(
    bins = 18,
    position = "identity",
    alpha = 0.48,
    color = "white",
    linewidth = 0.15,
    show.legend = FALSE
  ) +
  scale_fill_manual(values = species_colors) +
  theme_void() +
  theme(legend.position = "none")

right_histogram <- ggplot(iris, aes(Sepal.Width, fill = Species)) +
  geom_histogram(
    bins = 18,
    position = "identity",
    alpha = 0.48,
    color = "white",
    linewidth = 0.15,
    show.legend = FALSE
  ) +
  scale_fill_manual(values = species_colors) +
  coord_flip() +
  theme_void() +
  theme(legend.position = "none")

combined_plot <- (
  top_histogram + plot_spacer() +
    main_plot + right_histogram +
    plot_layout(widths = c(4, 1.15), heights = c(1.05, 4), guides = "collect")
) & theme(legend.position = "bottom")

ggsave(
  filename = args[[1]],
  plot = combined_plot,
  width = 9,
  height = 7,
  dpi = 160,
  bg = "white"
)
