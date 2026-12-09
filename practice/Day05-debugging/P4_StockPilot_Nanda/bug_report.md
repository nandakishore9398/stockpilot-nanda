# Bug Report: StockPilot Debugging Drill

**Name:** Ambure Nanda Kishore
**Date:** 09 - 12 - 2026 
**Total time taken:** 3 Hours  

| # | File : Line | Failing test / symptom | Root cause (in my own words) | What I changed | How I found it (where was my breakpoint? what did I watch?) | Time taken |
|---|---|---|---|---|---|---|
| 1 | inventory : Line 27 | test_reorder_at_exact_level : Line 16  | the qty was being compared with reorder_level the operator that needs to be used is <= insted used < | changed the comparsion operator | my breakpoint was on the line 27 | 10 Min|
| 2 | inventory : Line 32 | test_stock_value_includes_gst Line 22 | the functions was returning caluculated gst but not total amount including gst  | i have changed the return statement by adding calauculated gst with total amount and return it  | my breakpoint was on line 32 | 10 Min |
| 3 | inventory  Line  :35  |test_valid_sku Line : 26 | we have previously used slice to check the pattern but the index had to be starting from 4 but we have put 5  | i have changed the index from 5 to 4  | my breakpoint was on line 39 | 15 min  |
| 4 | inventory Line : 47 | test_big_order_gets_ten_percent Line : 36 | the discount was being calulated based on the first slab but was supposed be to calculated on the second slab and didnt add a condition so it was pointing only to first slab  | added another condition using "and"   | breakpoint was added on line 47  | 15 Min |
| 5 | inventory Line : 63 | test_stock_out_is_recorded_as_negative Line : 55 |we are supposed to raise an error if we input given was less than 1 but in the condition it was less than 0   | i added <= in order to account for the 0 as the input  | breakpoint was added on the line  63  | 20Min  |
| 6 | inventory Line :68 | test_stock_out_is_recorded_as_negative Line : 55 | the test is expecting output quantity in negative value but it was always being appended as a postive value  | a negative symbol was added to the qty while it was being appended to the movment list   | my breakpoint is at 73  | 15 Min|
| 7 | inventory Line : 78   | test_order_is_all_or_nothing Line : 66| it was all or nothing so even in the list of products if one product purchase hasnt happend then the purchase shouldnt happned but this function wasnt checking that and one purchase happend before checking the other product qunatity | i added a new for loop checking if all the products qunatity is available or not  | my breakpoint was on 67   | 20 Min |
| 8 | inventory Line : 89  |test_top_ordered_most_first Line : 74  | everything was good but in the sorted the list was setting up in ascending order    | i have added reverse  a built in parameter of sorted  that sort the values in descending order   | my breakpoint was on 79  | 15 Min  |
| 9 | inventory Line : 105 |test_load_csv_skips_bad_rows Line : 82 | when we are trying to convert the imported values from string to int we are facing value error because some of the elements are given in wrong format such elements should be passed to bad rows  | added value error in the except block along with key error   | breakpoint was on Line : 105  | 25 Min  |

## What I learned today
- I learned about debugging through vs code and i was able to identify the Errors and i was able to fix them 
- i have learned how to use breakpoints in order to identify Error and i have learned what step in , out , over means and how to use them properly 
- i have learned about the py test module of python and i learned how it is used to automate tests 

