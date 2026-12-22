# dataset-pipeline Specification

## Purpose

Acquires and prepares the CICIDS2017 benchmark dataset so that detection models are trained and evaluated on clean, multi-class flow records with an untouched held-out split.

## Requirements

### Requirement: Dataset acquisition and citation
The system SHALL download the eight MachineLearningCSV files of CICIDS2017 from the UNB/CIC source via a script, store them only in the gitignored `data/` directory, and record the original citation.

#### Scenario: Fresh setup
- **WHEN** the dataset download script is run on a clean machine
- **THEN** all eight CSV files are present under `data/` and no CSV file is staged by git

### Requirement: Cleaning and normalisation
The system SHALL merge the CSV files, strip whitespace from column names, remove duplicate rows, and handle NaN and infinite values before any training or evaluation.

#### Scenario: Dirty input rows
- **WHEN** merged records contain whitespace-padded headers, duplicates, NaN or infinite feature values
- **THEN** headers are trimmed, duplicates are removed and invalid values are handled without raising an error

### Requirement: Multi-class label preservation
The system SHALL retain the original multi-class labels, including DoS, DDoS, brute force FTP/SSH, port scan, web attacks, botnet, infiltration and heartbleed, rather than collapsing them to benign versus attack.

#### Scenario: Label audit
- **WHEN** the prepared dataset is inspected
- **THEN** all attack classes present in the source files remain distinct labels

### Requirement: Stratified splitting with held-out set
The system SHALL produce stratified train, validation and test splits and SHALL exclude the held-out test set from all feature selection, scaling, tuning and class-weight decisions.

#### Scenario: Tuning boundary
- **WHEN** a preprocessing or model parameter is tuned
- **THEN** only the training and validation splits are used, and held-out test metrics are computed once after tuning

### Requirement: Class imbalance handling
The system SHALL support class weighting as the primary imbalance strategy and MAY offer SMOTE or undersampling as a documented comparison.

#### Scenario: Minority class training
- **WHEN** a classifier is trained on the imbalanced training split
- **THEN** class weights are derived from the training split and applied without using held-out labels
