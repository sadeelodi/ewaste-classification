# E-waste classification

Reconstruction of my ISEF 2023 project; original code and data were lost; rebuilt from my notes.

I grew up in an area heavily polluted by e-waste. I wanted to see whether a camera could identify discarded electronics well enough to sort them automatically.

## Original project

My original SVM used handcrafted color, edge and GLCM texture features. I reported 87% accuracy. Parts looked alike and had similar colors, and the model struggled when the lighting changed. I switched to a PyTorch CNN and reported 93% accuracy using 5-fold cross-validation on about 700 images. I deployed the CNN on a Raspberry Pi for real-time sorting. A web dashboard displayed results stored in a cloud-hosted MySQL database. These historical figures come from my notes and have not been reproduced here.

## Reconstruction status

The data pipeline is the first stage. The new dataset and labels are documented in [DATASET.md](DATASET.md). Model performance is unmeasured. Inference is not benchmarked on a Pi.

Planned system

```mermaid
flowchart LR
  Camera --> Pi[Pi classifier]
  Pi -->|Confident| Sorter
  Pi -->|Low confidence| Hold[Unknown · no sorting]
  Pi --> API --> MySQL
  API --> Dashboard
```
