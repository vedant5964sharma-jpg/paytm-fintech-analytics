# Final Recommendation

The recommended fixed-split deployment candidate is **Decision Tree**: accuracy 0.770, precision 0.421, recall 0.400, F1 0.410, and ROC-AUC 0.745. Decision Tree wins the stated test-set comparison, but production deployment should additionally require calibration, fairness, stability, threshold and policy reviews. Isolation Forest recovered 73.33% of seeded anomalies and should remain a complementary transaction-risk feature.
