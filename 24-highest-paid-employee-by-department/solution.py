from pyspark.sql import SparkSession, Window
from pyspark.sql.functions import col, dense_rank

spark = SparkSession.builder.appName("PySpark").getOrCreate()
employees_df = spark.read \
    .option("header", True) \
    .option("inferSchema", True) \
    .csv("/workspaces/pyspark/datasets/employees.csv")

employee_window = Window.partitionBy("department").orderBy(col("salary").desc())

employees_df = employees_df.withColumn("rank",\
                                       dense_rank().over(employee_window))\
                                        .filter(col("rank") == 1)\
                                        .drop("rank")

employees_df.show()