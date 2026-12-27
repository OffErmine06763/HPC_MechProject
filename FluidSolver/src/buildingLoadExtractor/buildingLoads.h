#ifndef buildingLoads_H
#define buildingLoads_H

#include "fvMeshFunctionObject.H"
#include "volFields.H"
#include "surfaceFields.H"

#include <vector>

namespace Foam
{

class buildingLoads : public functionObjects::fvMeshFunctionObject
{
private:
    wordList patchNames_;
    word pressureFieldName_;

    std::vector<label> patchIDs_;
    std::vector<fileName> outputDirs_;

    void calculateLoads();

public:

    TypeName("buildingLoads");

    buildingLoads(const word& name, const Time& runTime, const dictionary& dict);
    virtual ~buildingLoads() = default;

    // Read configuration
    virtual bool read(const dictionary& dict);

    // Execute
    virtual bool execute();

    // Write
    virtual bool write();
};

}

#endif
