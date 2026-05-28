#!/bin/bash

# Test all 13 techniques - Report final results

test_dir='/Users/jzegarram/mineria-parcial/test_csvs'
base_url='http://localhost:8000'

passed=0
failed=0

echo "=============================================================================="
echo "ENDPOINT TEST: /api/features/analyze-normalized"
echo "=============================================================================="
echo ""
echo "Testing all 13 feature selection techniques..."
echo ""

run_test() {
  local num=$1
  local tech=$2
  local csv=$3
  local task=$4

  code=$(curl -s -X POST "$base_url/api/features/analyze-normalized" \
    -F "file=@$test_dir/$csv" \
    -F "target_column=target" \
    -F "technique=$tech" \
    -F "k=2" \
    -F "task_type=$task" \
    -w "%{http_code}" -o /tmp/test_$num.json 2>/dev/null)

  if [ "$code" = "200" ]; then
    # Verify response structure
    if grep -q '"status":"success"' /tmp/test_$num.json 2>/dev/null; then
      echo "✅ PASS  | $tech"
      return 0
    else
      echo "❌ FAIL  | $tech (invalid response)"
      return 1
    fi
  else
    echo "❌ FAIL  | $tech (HTTP $code)"
    return 1
  fi
}

# Test each technique
run_test 1  "lasso"                       "1_lasso.csv"                          "regression"     && ((passed++)) || ((failed++))
run_test 2  "rfe"                         "2_rfe.csv"                            "regression"     && ((passed++)) || ((failed++))
run_test 3  "decision_trees_numeric"      "3_decision_trees_numeric.csv"         "regression"     && ((passed++)) || ((failed++))
run_test 4  "decision_trees_classifier"   "4_decision_trees_classifier.csv"      "classification" && ((passed++)) || ((failed++))
run_test 5  "random_forest_classifier"    "5_random_forest_classifier.csv"       "classification" && ((passed++)) || ((failed++))
run_test 6  "xgboost_classifier"          "6_xgboost_classifier.csv"             "classification" && ((passed++)) || ((failed++))
run_test 7  "mutual_info_classif"         "7_mutual_information_numeric.csv"     "classification" && ((passed++)) || ((failed++))
run_test 8  "mutual_info_classif_cat"     "8_mutual_information_classifier.csv"  "classification" && ((passed++)) || ((failed++))
run_test 9  "catboost"                    "9_catboost_classifier.csv"            "classification" && ((passed++)) || ((failed++))
run_test 10 "target_encoding_pearson"     "10_target_encoding_pearson.csv"       "regression"     && ((passed++)) || ((failed++))
run_test 11 "relieff"                     "11_relieff.csv"                       "classification" && ((passed++)) || ((failed++))
run_test 12 "decision_trees_regressor"    "12_correlation_filter_numeric.csv"    "regression"     && ((passed++)) || ((failed++))
run_test 13 "random_forest_classifier_cat" "13_chi_square_classifier.csv"        "classification" && ((passed++)) || ((failed++))

echo ""
echo "=============================================================================="
echo "FINAL RESULTS"
echo "=============================================================================="
echo "✅ Passed:  $passed/13"
echo "❌ Failed:  $failed/13"
echo "Success rate: $(( passed * 100 / 13 ))%"
echo ""

if [ $passed -eq 13 ]; then
  echo "🎉 ALL TESTS PASSING! 🎉"
  exit 0
elif [ $passed -ge 10 ]; then
  echo "⚠️  Most tests passing, but some need fixes"
  exit 1
else
  echo "❌ Too many failures - needs implementation work"
  exit 2
fi
