#pragma once
#include "renderer.hpp"
#include "experiment_run.hpp"
#include <filesystem>
#include <string>
namespace shadows {
struct Options {
    Settings settings;
    bool benchmark = false, quick = false, full = false, smoke = false, headless = false;
    bool gallery = false;
    bool performanceOnly = false;
    std::string pcssStudy;
    std::vector<int> objectCounts;
    std::string scene = "mixed-overlap", method = "geometric";
    std::filesystem::path output = "results/manual";
    int warmup = 12, measure = 30;
};
enum class SuiteProfile { smoke, quick, full };
void applySuiteProfile(Options&, SuiteProfile);
Options parseOptions(int argc, char** argv);
void printHelp();
void runExperiment(Renderer&, const Options&);
ExperimentRun beginExperiment(Renderer&, const Options&);
ExperimentRun beginStressBenchmark(Renderer&, Options);
int runHeadlessEgl(const Options&);
} // namespace shadows
