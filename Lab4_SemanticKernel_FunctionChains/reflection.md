# Lab 4 Reflection (draft: reword in your own words)

**1. Why did you select this particular application?**
I run a small D2C clothing brand, and cleaning order data and making reports is something I would really have to do. I also already had the orders dataset from Lab 3, so this lab turns that data into an automated workflow.

**2. What is the role of Semantic Kernel in your application?**
Semantic Kernel is the framework that holds and runs my functions. I wrote normal Python functions, marked them with `@kernel_function`, and registered them as plugins in a Kernel. The kernel then runs any of them by plugin name and function name using `kernel.invoke()`, which gives one standard way to call every function.

**3. What functions did you develop, and how are they connected?**
Five functions: `load_orders`, `fill_missing_values`, `remove_outliers`, `analyse_orders` and `generate_report`. They are connected in a chain. The first three pass the path of a saved CSV file to the next one, `analyse_orders` passes JSON text, and `generate_report` turns that into the final report.

**4. How does the service wrapper manage function execution?**
The `SKServiceWrapper` class creates the kernel, registers the plugins and has two main methods. `run_function()` runs one function. `run_chain()` runs a list of steps in order, takes the output of each step as the input of the next, prints each intermediate result, and stops with a clear error message if a step fails.

**5. How does function chaining improve data processing and automation?**
Instead of calling five functions by hand and passing results around myself, one `run_chain()` call does everything in the right order. This saves time, avoids mistakes such as running steps in the wrong order, makes the workflow repeatable on new data, and keeps each step small and reusable.

**6. What challenges did you encounter, and how did you resolve them?**
Fill this in with your own experience when you run it. Possible points from the build: Semantic Kernel wraps errors several times, so the error message was hard to read, and I wrote a small helper that finds the original message. Semantic Kernel functions work best with simple inputs and outputs, so I passed file paths and JSON text between steps instead of whole tables. I also silenced the extra Semantic Kernel log lines so only my clear messages show.

**7. How would you extend your application to solve a more complex data science problem?**
Add more plugins such as customer segmentation and feature engineering, add a machine learning step that predicts which orders will be returned, connect the wrapper to my Lab 3 FastAPI service so the pipeline can be started through an API, and add a language model function to write the report in natural language.
