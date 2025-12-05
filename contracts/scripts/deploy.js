async function main() {
  const [deployer] = await ethers.getSigners();
  console.log("Deploying contracts with the account:", deployer.address);

  // Deploy the Alert contract
  const AlertContract = await ethers.getContractFactory("AlertMessagePropagation");
  const alertContract = await AlertContract.deploy();
  await alertContract.waitForDeployment();
  console.log("AlertMessagePropagation deployed to:", await alertContract.getAddress());

  // Deploy the IPS contract
  const IPSContract = await ethers.getContractFactory("AttackPreventionAccessControl");
  const ipsContract = await IPSContract.deploy();
  await ipsContract.waitForDeployment();
  console.log("AttackPreventionAccessControl deployed to:", await ipsContract.getAddress());
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });