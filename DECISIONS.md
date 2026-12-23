# Decisions

## Data

Using the original export's augmented training folder could put transformed copies into evaluation. I excluded it and grouped visually related shots before splitting. The original source prefixes in filenames describe provenance only. The CSV defines the new splits.

Personal note to add — Which items and lighting conditions best match the original setup?

## Classical baseline

Handcrafted color, edge and texture features gave me an interpretable starting point. Similar colors under different lighting caused problems in the original system.

Personal note to add — Which parts did the SVM confuse?

## CNN

The original lighting failures motivated learning features directly from images.

Personal note to add — Which model size makes sense for the Pi, and why?

## Edge inference

Personal note to add — How should uncertain predictions affect sorting?

## Backend and dashboard

Personal note to add — What should an operator see first?

## Review

Personal note to add — What would I change after testing on new devices?
