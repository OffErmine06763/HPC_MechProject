#include "buildingLoads.h"

#include "addToRunTimeSelectionTable.H"
#include "OFstream.H"
#include "OSspecific.H"
#include "volFields.H"

namespace Foam
{

defineTypeNameAndDebug(buildingLoads, 0);

addToRunTimeSelectionTable(functionObject, buildingLoads, dictionary);


buildingLoads::buildingLoads(const word& name, const Time& runTime, const dictionary& dict)
    : fvMeshFunctionObject(name, runTime, dict), patchNames_(), pressureFieldName_(""), patchIDs_()
{
    read(dict);
}


// Read configuration

bool buildingLoads::read(const dictionary& dict)
{
    fvMeshFunctionObject::read(dict);

    dict.readIfPresent("patches", patchNames_);
    dict.readIfPresent("pressureField", pressureFieldName_);

    // Validate patches
    forAll(patchNames_, patchi)
    {
        const word& patchName = patchNames_[patchi];
        const label patchID = mesh_.boundaryMesh().findPatchID(patchName);
        
        if (patchID < 0)
            FatalErrorInFunction << "Cannot find patch " << patchName << exit(FatalError);
        patchIDs_.push_back(patchID);
    }

    // Create output directories
    forAll(patchNames_, patchi)
    {
        const word& patchName = patchNames_[patchi];
        const fileName outputDir = mesh_.time().globalPath() / "loads" / patchName;
        outputDirs_.push_back(outputDir);
        mkDir(outputDir);
    }

    return true;
}


// Execute

bool buildingLoads::execute()
{
    return true;
}


// Write results

bool buildingLoads::write()
{
    forAll(patchIDs_, patchi)
    {
        const label& patchID = patchIDs_[patchi];
        const fileName& outputDir = outputDirs_[patchi];

        // Retrieve the pressure and shear stress field
        const volScalarField& p   = mesh_.lookupObject<volScalarField>(pressureFieldName_);
        // const volVectorField& tau = mesh_.lookupObject<volVectorField>("wallShearStress");

        // Retrieve the building patch
        const fvPatch& patch = mesh_.boundary()[patchID];

        const vectorField& Sf = patch.Sf();
        const vectorField& Cf = patch.Cf();

        const scalarField& pPatch = p.boundaryField()[patchID];
        // const fvPatchVectorField& tauPatch = tau.boundaryField()[patchID];

        // One CSV file per timestep
        const fileName outputFile = outputDir / (mesh_.time().timeName() + ".csv");
        OFstream file(outputFile);

        // CSV header
        file
            << "faceID,"
            << "center_x,center_y,center_z,"
            << "normal_x,normal_y,normal_z,"
            << "area,pressure,"
            << "pFx,pFy,pFz,"
            // << "sFx,sFy,sFz,"
            << nl;

        // Loop over faces
        forAll(Sf, faceI)
        {
            const scalar area     = mag(Sf[faceI]);
            const vector normal   = Sf[faceI] / area;
            const vector centre   = Cf[faceI];
            const scalar pressure = pPatch[faceI];

            // Pressure and shear force on the solid.
            const vector p_force = -pressure * Sf[faceI];
            // const vector s_force = tauPatch[faceI] * area;

            file
                << faceI << ","
                << centre.x() << "," << centre.y() << "," << centre.z() << "," 
                << normal.x() << "," << normal.y() << "," << normal.z() << "," 
                << area << "," << pressure << ","
                << p_force.x() << "," << p_force.y() << "," << p_force.z() << ","
                // << s_force.x() << "," << s_force.y() << "," << s_force.z() << ","
                << nl;
        }

        Info << "buildingLoads: wrote " << outputFile << endl;
    }

    return true;
}

}
