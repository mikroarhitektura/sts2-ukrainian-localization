using MegaCrit.Sts2.Core.Modding;
using SmartFormat.Utilities;

namespace UkrainianLocalization;

/// <summary>
/// The Ukrainian texts replace the English tables, so the game formats them with the "en" culture.
/// SmartFormat's English plural rule maps three forms to 0 | 1 | other, which gives "1 картки", "2 карток".
/// Three-form plurals ({X:plural:картка|картки|карток}) get the Ukrainian rule (1 | 2-4 | 5+);
/// two- and four-form plurals keep the English behaviour they were written for.
/// </summary>
[ModInitializer("Initialize")]
public static class MainFile
{
    public const string ModId = "UkrainianLocalization";

    public static void Initialize()
    {
        PluralRules.IsoLangToDelegate["en"] = Rule;
    }

    private static int Rule(decimal value, int count) => count switch
    {
        2 => value == 1m ? 0 : 1,
        3 => Ukrainian(value),
        4 => value < 0m ? 0 : value == 0m ? 1 : value == 1m ? 2 : 3,
        _ => -1,
    };

    private static int Ukrainian(decimal value)
    {
        if (value != decimal.Truncate(value)) return 1; // fractions: "2,5 картки"
        decimal n = decimal.Abs(value);
        decimal mod10 = n % 10m, mod100 = n % 100m;
        if (mod10 == 1m && mod100 != 11m) return 0;
        if (mod10 >= 2m && mod10 <= 4m && (mod100 < 12m || mod100 > 14m)) return 1;
        return 2;
    }
}
