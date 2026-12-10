cmake_minimum_required(VERSION 3.25)
project(hello LANGUAGES C)

add_library(hello STATIC src/hello.c)
target_include_directories(hello PUBLIC include)
target_compile_features(hello PUBLIC c_std_11)
target_compile_options(hello PRIVATE -Wall -Wextra -Werror)

enable_testing()
add_executable(test_hello tests/test_hello.c)
target_link_libraries(test_hello PRIVATE hello)
add_test(NAME ReqHello001.add COMMAND test_hello add)
add_test(NAME ReqHello002.clamp COMMAND test_hello clamp)
