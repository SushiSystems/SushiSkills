/**************************************************************************/
/* tolerance.hpp                                                          */
/**************************************************************************/
/*                          This file is part of:                         */
/*                               SushiSkills                              */
/*               https://github.com/SushiSystems/SushiSkills              */
/*                         https://sushisystems.io                        */
/**************************************************************************/
/* Copyright (c) 2026-present Mustafa Garip & Sushi Systems               */
/*                                                                        */
/* Licensed under the Apache License, Version 2.0 (the "License"); you    */
/* may not use this file except in compliance with the License. You may   */
/* obtain a copy of the License at                                        */
/*                                                                        */
/*     https://www.apache.org/licenses/LICENSE-2.0                        */
/*                                                                        */
/* Unless required by applicable law or agreed to in writing, software    */
/* distributed under the License is distributed on an "AS IS" BASIS,      */
/* WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or        */
/* implied. See the License for the specific language governing           */
/* permissions and limitations under the License.                         */
/**************************************************************************/

/**
 * @file tolerance.hpp
 * @brief Derives floating-point tolerances from rounding bounds, so no test types an epsilon.
 * @author Mustafa Garip
 */

#pragma once

#include <cmath>
#include <cstddef>
#include <limits>
#include <sstream>
#include <string>

/**
 * @brief Holds the comparison helper every test of the repository uses for computed values.
 */
namespace TestSupport
{

/**
 * @brief Holds the one threshold the ratio of error to bound is held to.
 */
inline constexpr double K_THRESHOLD = 16.0;

/**
 * @brief Holds a measured error, its rounding bound and how much of the bound it uses.
 */
struct ErrorRatio
{
    double error;     /**< Absolute difference between the computed and the reference value. */
    double bound;     /**< Rounding bound the error is measured against. */
    double ratio;     /**< error over bound; infinite when the bound is zero and the error not. */
    double threshold; /**< The threshold the ratio is held to. */

    /**
     * @brief Returns whether the ratio is a number within the threshold.
     */
    [[nodiscard]] bool is_within() const noexcept
    {
        return !std::isnan(ratio) && ratio <= threshold;
    }

    /**
     * @brief Returns one line naming the error, the bound, the ratio and the threshold.
     */
    [[nodiscard]] std::string describe() const
    {
        std::ostringstream text;
        text << "error " << error << ", bound " << bound << ", ratio " << ratio
             << ", threshold " << threshold;
        return text.str();
    }
};

/**
 * @brief Returns the unit roundoff u of a floating-point type: half its machine epsilon.
 * @tparam Real A floating-point type.
 */
template <typename Real>
[[nodiscard]] constexpr double unit_roundoff() noexcept
{
    return static_cast<double>(std::numeric_limits<Real>::epsilon()) / 2.0;
}

/**
 * @brief Measures the error of a computed value against a bound the caller derived.
 * @param bound Non-negative; zero accepts only an exact result.
 */
[[nodiscard]] inline ErrorRatio measure_error(double computed, double reference, double bound,
                                              double threshold = K_THRESHOLD) noexcept
{
    double const error = std::fabs(computed - reference);
    double ratio = 0.0;
    if (std::isnan(error) || std::isnan(bound))
        ratio = std::numeric_limits<double>::quiet_NaN();
    else if (bound > 0.0)
        ratio = error / bound;
    else if (error > 0.0)
        ratio = std::numeric_limits<double>::infinity();
    return ErrorRatio{error, bound, ratio, threshold};
}

/**
 * @brief Measures a sum of count products against count * u * (the sum of their magnitudes).
 * @tparam Real The type the sum was computed in.
 * @param magnitude_sum The sum of |a_i * b_i| over the products.
 */
template <typename Real>
[[nodiscard]] ErrorRatio measure_sum_of_products(double computed, double reference,
                                                 std::size_t count, double magnitude_sum,
                                                 double threshold = K_THRESHOLD) noexcept
{
    double const bound = static_cast<double>(count) * unit_roundoff<Real>() * magnitude_sum;
    return measure_error(computed, reference, bound, threshold);
}

/**
 * @brief Measures a value made by rounded operations against operations * u * |reference|.
 * @tparam Real The type the value was computed in.
 */
template <typename Real>
[[nodiscard]] ErrorRatio measure_operations(double computed, double reference,
                                            std::size_t operations,
                                            double threshold = K_THRESHOLD) noexcept
{
    double const bound = static_cast<double>(operations) * unit_roundoff<Real>() *
                         std::fabs(reference);
    return measure_error(computed, reference, bound, threshold);
}

} // namespace TestSupport
