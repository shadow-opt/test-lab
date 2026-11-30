add_executable(capers
    src/main.cpp
    src/Dog.cpp
    src/CapersRepository.cpp
)

target_include_directories(capers PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_link_libraries(capers PRIVATE
    course_utils
)

target_compile_features(capers PRIVATE cxx_std_17)
